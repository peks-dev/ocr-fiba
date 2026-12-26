"""
Agent-ready tool layer for the FIBA OCR engine.

The toolbox exposes atomic operations over the existing OCR components. It does
not replace Cropper, Extractor, or ValidationEngine; it gives callers a stable
structured contract around them.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from functools import cached_property
from pathlib import Path
from typing import Any

from ocr_engine_core.artifacts import ArtifactStore
from ocr_engine_core.config.pipeline_config import PipelineConfig
from ocr_engine_core.correction import (
    CellQuery,
    CellReader,
    CellReadResult,
    CorrectionEngine,
    cells_by_team_label,
    parse_cell_readings,
)
from ocr_engine_core.cropper import Cropper
from ocr_engine_core.enhancer import enhance_sections as enhance_section_images
from ocr_engine_core.exceptions import CroppingError, ErrorCode, InputError
from ocr_engine_core.extractor import Extractor
from ocr_engine_core.orientation import detect_and_fix_orientation
from ocr_engine_core.output_builder import build_final_output as build_output
from ocr_engine_core.preprocessor import preprocess_sheet as isolate_sheet
from ocr_engine_core.providers import create_provider
from ocr_engine_core.providers.base import TokenUsage
from ocr_engine_core.tracing import RunTracer
from ocr_engine_core.types import Artifact, ProviderUsage, RunContext, StepTrace, ToolResult
from ocr_engine_core.utils.image_utils import normalize_exif_orientation, read_image
from ocr_engine_core.validation import ValidationEngine

ProgressCallback = Callable[[str, dict[str, Any]], None]


class OcrToolbox:
    """Composable OCR operations with structured results and tracing."""

    def __init__(self, config: PipelineConfig):
        self.config = config
        cropper_fallback = config.get_cropper_fallback()
        self.cropper = Cropper.from_config(
            provider_type=config.cropper_provider,
            model_name=config.cropper_model,
            api_key=config.get_cropper_api_key(),
            fallback_provider_type=cropper_fallback[0] if cropper_fallback else None,
            fallback_model_name=cropper_fallback[1] if cropper_fallback else None,
            fallback_api_key=cropper_fallback[2] if cropper_fallback else None,
        )
        self.extractor = self._build_extractor(config)
        self.validation_engine = ValidationEngine(plugins=config.validation_plugins)

    @cached_property
    def correction_engine(self) -> CorrectionEngine:
        return CorrectionEngine(mode=self.config.correction_mode)

    def create_context(
        self,
        image_path: Path,
        output_dir: Path | None = None,
        *,
        run_id: str | None = None,
        runs_dir: Path = Path("runs"),
        use_run_layout: bool = False,
    ) -> RunContext:
        if use_run_layout:
            return RunContext.create_run(image_path, runs_dir, run_id=run_id)
        if output_dir is None:
            output_dir = Path("outputs") / f"{image_path.stem}-sections"
        return RunContext.create(image_path, output_dir, run_id=run_id)

    def preprocess_sheet(
        self,
        context: RunContext,
        *,
        tracer: RunTracer | None = None,
    ) -> ToolResult:
        preprocessed_path = context.output_dir / f"{context.input_path.stem}-recortada.jpg"
        exif_path = context.output_dir / f"{context.input_path.stem}-exif.jpg"
        warnings: list[dict[str, Any]] = []

        with self._step(
            context,
            tracer,
            "preprocess_sheet",
            input={"image_path": context.input_path},
        ) as (trace, active_tracer):
            try:
                exif_transposed = normalize_exif_orientation(context.input_path, exif_path)
            except OSError as exc:
                raise InputError(
                    "La imagen está dañada o no se puede leer",
                    code=ErrorCode.INPUT_IMAGE_UNREADABLE,
                ) from exc

            try:
                isolate_sheet(exif_path, preprocessed_path)
                exif_path.unlink(missing_ok=True)
                processed_image = preprocessed_path
                used_fallback = False
                artifacts = [
                    Artifact(
                        name=preprocessed_path.name,
                        path=preprocessed_path,
                        kind="image",
                        mime_type="image/jpeg",
                    )
                ]
            except ValueError as exc:
                processed_image = exif_path
                used_fallback = True
                artifacts = [
                    Artifact(
                        name=exif_path.name,
                        path=exif_path,
                        kind="image",
                        mime_type="image/jpeg",
                    )
                ]
                warning = {
                    "type": "preprocess_fallback",
                    "message": str(exc),
                    "fallback": "original_image",
                }
                warnings.append(warning)

            orientation_checked = False
            applied_rotation_cw = 0
            orientation_source = "none"
            orientation_confidence: float | None = None
            orientation_fallback_reason: str | None = None
            orientation_usage: ProviderUsage | None = None

            if self.config.orientation_enabled and self.config.orientation_mode != "off":
                processed_arr = read_image(processed_image)
                height, width = processed_arr.shape[:2]
                is_landscape = width > height
                if is_landscape or self.config.orientation_mode == "always":
                    orientation_checked = True
                    cropper = getattr(self, "cropper", None)
                    fallback_provider = cropper.provider if cropper is not None else None
                    fallback_llm_provider = (
                        cropper.fallback_provider if isinstance(cropper, Cropper) else None
                    )
                    processed_image, decision = detect_and_fix_orientation(
                        processed_image,
                        config=self.config,
                        fallback_provider=fallback_provider,
                        fallback_llm_provider=fallback_llm_provider,
                        output_path=processed_image,
                        thumbnail_dir=context.output_dir,
                        is_landscape=is_landscape,
                    )
                    applied_rotation_cw = decision.rotation_cw
                    orientation_source = decision.source
                    orientation_confidence = decision.confidence
                    orientation_fallback_reason = decision.fallback_reason
                    if decision.warnings:
                        warnings.extend(decision.warnings)
                    if decision.usage.total_tokens > 0 or decision.source != "none":
                        usage_provider = decision.provider or (
                            self.config.cropper_provider
                            if decision.source == "llm_fallback"
                            else self.config.orientation_provider
                        )
                        orientation_usage = ProviderUsage.from_usage(
                            decision.usage,
                            provider=usage_provider,
                            model=decision.model,
                        )

            output = {
                "processed_image": processed_image,
                "used_fallback": used_fallback,
                "exif_transposed": exif_transposed,
                "orientation_checked": orientation_checked,
                "applied_rotation_cw": applied_rotation_cw,
                "orientation_source": orientation_source,
                "orientation_confidence": orientation_confidence,
                "orientation_fallback_reason": orientation_fallback_reason,
            }

            trace.complete(
                output=output,
                artifacts=artifacts,
                warnings=warnings,
                usage=orientation_usage,
            )
            return self._success(
                context,
                active_tracer,
                trace,
                data=output,
                artifacts=artifacts,
                warnings=warnings,
                usage=orientation_usage,
            )

    def detect_sections(
        self,
        context: RunContext,
        image_path: Path,
        *,
        tracer: RunTracer | None = None,
    ) -> ToolResult:
        with self._step(
            context,
            tracer,
            "detect_sections",
            input={"image_path": image_path},
        ) as (trace, active_tracer):
            warnings: list[dict[str, Any]] = []
            extra_artifacts: list[Artifact] = []
            orientation_meta: dict[str, Any] = {}
            orientation_usage_record: ProviderUsage | None = None
            target_image = image_path

            try:
                pixel_boxes, meta = self.cropper.detect_and_crop_sections(
                    target_image, context.output_dir
                )
            except CroppingError as exc:
                already_checked = any(
                    step.step == "preprocess_sheet"
                    and step.output.get("orientation_checked")
                    for step in active_tracer.steps
                )
                should_retry_orientation = (
                    exc.code == ErrorCode.CROP_LAYOUT_INVALID
                    and self.config.orientation_enabled
                    and self.config.orientation_mode == "on_demand"
                    and not already_checked
                )
                if not should_retry_orientation:
                    raise

                safe_output = (
                    image_path
                    if _is_path_within(image_path, context.output_dir)
                    else context.output_dir / f"{image_path.stem}-oriented.jpg"
                )
                fallback_llm_provider = (
                    self.cropper.fallback_provider if isinstance(self.cropper, Cropper) else None
                )
                rotated_path, decision = detect_and_fix_orientation(
                    image_path,
                    config=self.config,
                    fallback_provider=self.cropper.provider,
                    fallback_llm_provider=fallback_llm_provider,
                    output_path=safe_output,
                    thumbnail_dir=context.output_dir,
                )
                if decision.warnings:
                    warnings.extend(decision.warnings)
                if decision.usage.total_tokens > 0:
                    orient_provider = decision.provider or (
                        self.config.cropper_provider
                        if decision.source == "llm_fallback"
                        else self.config.orientation_provider
                    )
                    orientation_usage_record = ProviderUsage.from_usage(
                        decision.usage,
                        provider=orient_provider,
                        model=decision.model,
                    )
                if decision.rotation_cw == 0:
                    raise

                target_image = rotated_path
                if rotated_path != image_path:
                    extra_artifacts.append(
                        Artifact(
                            name=rotated_path.name,
                            path=rotated_path,
                            kind="image",
                            mime_type="image/jpeg",
                        )
                    )
                warnings.append(
                    {
                        "type": "orientation_retry_after_layout_error",
                        "message": (
                            f"Layout inválido en primer intento; imagen rotada "
                            f"{decision.rotation_cw}° CW ({decision.source}) y reintentada."
                        ),
                        "initial_error": exc.message,
                        "applied_rotation_cw": decision.rotation_cw,
                        "orientation_source": decision.source,
                        "orientation_confidence": decision.confidence,
                        "orientation_fallback_reason": decision.fallback_reason,
                    }
                )
                orientation_meta = {
                    "orientation_retry_after_layout_error": True,
                    "applied_rotation_cw": decision.rotation_cw,
                    "orientation_source": decision.source,
                    "orientation_confidence": decision.confidence,
                    "orientation_fallback_reason": decision.fallback_reason,
                }
                pixel_boxes, meta = self.cropper.detect_and_crop_sections(
                    target_image, context.output_dir
                )

            meta_warnings = getattr(meta, "warnings", None)
            if isinstance(meta_warnings, list) and meta_warnings:
                warnings.extend(meta_warnings)

            detection_usage = ProviderUsage.from_usage(
                meta.usage,
                provider=meta.detector,
                model=meta.model,
            )
            usage = (
                ProviderUsage.combine([detection_usage, orientation_usage_record])
                if orientation_usage_record is not None
                else detection_usage
            )
            artifacts = [
                *extra_artifacts,
                Artifact(name="boxes.json", path=context.output_dir / "boxes.json", kind="json"),
                *[
                    Artifact(
                        name=f"{box.name}.png",
                        path=context.output_dir / f"{box.name}.png",
                        kind="image",
                        mime_type="image/png",
                    )
                    for box in pixel_boxes
                ],
            ]
            data = {
                "pixel_boxes": pixel_boxes,
                "sections": [box.name for box in pixel_boxes],
                "meta": meta,
                **orientation_meta,
            }
            trace.complete(
                output={"sections": data["sections"], **orientation_meta},
                artifacts=artifacts,
                warnings=warnings,
                usage=usage,
            )
            return self._success(
                context,
                active_tracer,
                trace,
                data=data,
                artifacts=artifacts,
                warnings=warnings,
                usage=usage,
            )

    def crop_team_fouls(
        self,
        context: RunContext,
        *,
        tracer: RunTracer | None = None,
    ) -> ToolResult:
        with self._step(
            context,
            tracer,
            "crop_team_fouls",
            input={"sections_dir": context.output_dir},
        ) as (trace, active_tracer):
            fouls_boxes, meta = self.cropper.detect_and_crop_team_fouls(context.output_dir)
            meta_warnings = getattr(meta, "warnings", None)
            warnings = list(meta_warnings) if isinstance(meta_warnings, list) else []
            usage = ProviderUsage.from_usage(
                meta.usage,
                provider=meta.detector,
                model=meta.model,
            )
            artifacts = [
                Artifact(name="fouls_boxes.json", path=context.output_dir / "fouls_boxes.json", kind="json"),
                *[
                    Artifact(
                        name=f"{box.name}.png",
                        path=context.output_dir / f"{box.name}.png",
                        kind="image",
                        mime_type="image/png",
                    )
                    for box in fouls_boxes
                ],
            ]
            data = {
                "pixel_boxes": fouls_boxes,
                "sections": [box.name for box in fouls_boxes],
                "meta": meta,
            }
            trace.complete(
                output={"sections": data["sections"]},
                artifacts=artifacts,
                warnings=warnings,
                usage=usage,
            )
            return self._success(
                context,
                active_tracer,
                trace,
                data=data,
                artifacts=artifacts,
                warnings=warnings,
                usage=usage,
            )

    def enhance_sections(
        self,
        context: RunContext,
        *,
        tracer: RunTracer | None = None,
    ) -> ToolResult:
        with self._step(
            context,
            tracer,
            "enhance_sections",
            input={
                "sections_dir": context.output_dir,
                "grid_removal": self.config.grid_removal,
                "gamma": self.config.gamma,
            },
        ) as (trace, active_tracer):
            enhanced = enhance_section_images(
                context.output_dir,
                grid_removal=self.config.grid_removal,
                gamma=self.config.gamma,
            )
            artifacts = [
                Artifact(
                    name=name,
                    path=context.output_dir / name,
                    kind="image",
                    mime_type="image/png",
                )
                for name in enhanced
            ]
            data = {"enhanced": enhanced}
            trace.complete(output=data, artifacts=artifacts)
            return self._success(
                context,
                active_tracer,
                trace,
                data=data,
                artifacts=artifacts,
            )

    def extract_sections(
        self,
        context: RunContext,
        *,
        tracer: RunTracer | None = None,
    ) -> ToolResult:
        with self._step(
            context,
            tracer,
            "extract_sections",
            input={"sections_dir": context.output_dir},
        ) as (trace, active_tracer):
            extracted, usage_raw = self.extractor.extract_all_sections(
                context.output_dir,
                max_workers=self.config.extractor_max_workers,
            )
            extract_meta = extracted.get("_meta")
            meta_dict = extract_meta if isinstance(extract_meta, dict) else {}
            extractor_provider = meta_dict.get("extractor_provider") or self.config.extractor_provider
            extractor_model = meta_dict.get("extractor_model") or self.config.extractor_model
            raw_warnings = meta_dict.get("fallback_warnings")
            warnings = list(raw_warnings) if isinstance(raw_warnings, list) else []
            usage = ProviderUsage.from_usage(
                usage_raw,
                provider=extractor_provider,
                model=extractor_model,
            )
            sections = [key for key in extracted.keys() if key != "_meta"]
            data = {"extracted": extracted, "sections": sections}
            trace.complete(output={"sections": sections}, warnings=warnings, usage=usage)
            return self._success(
                context,
                active_tracer,
                trace,
                data=data,
                warnings=warnings,
                usage=usage,
            )

    def build_final_output(
        self,
        context: RunContext,
        extracted: dict[str, Any],
        *,
        processing_time_ms: int,
        token_usage: TokenUsage,
        tracer: RunTracer | None = None,
    ) -> ToolResult:
        with self._step(context, tracer, "build_final_output") as (trace, active_tracer):
            extract_meta = extracted.get("_meta") if isinstance(extracted, dict) else None
            meta_dict = extract_meta if isinstance(extract_meta, dict) else {}
            actual_extractor_model = (
                meta_dict.get("extractor_model") or self.config.extractor_model
            )
            actual_extractor_provider = (
                meta_dict.get("extractor_provider") or self.config.extractor_provider
            )
            result = build_output(
                extracted,
                processing_time_ms=processing_time_ms,
                model=actual_extractor_model,
                token_usage={
                    "prompt_tokens": token_usage.prompt_tokens,
                    "completion_tokens": token_usage.completion_tokens,
                    "total_tokens": token_usage.total_tokens,
                },
            )
            result["meta"]["cropper"] = f"{self.config.cropper_provider}:{self.config.cropper_model}"
            result["meta"]["extractor"] = f"{actual_extractor_provider}:{actual_extractor_model}"
            output = {
                "has_header": bool(result.get("header")),
                "has_team_a": bool(result.get("team_a")),
                "has_team_b": bool(result.get("team_b")),
                "has_progressive_score": bool(result.get("progressive_score")),
                "has_footer": bool(result.get("footer")),
            }
            trace.complete(output=output)
            return self._success(
                context,
                active_tracer,
                trace,
                data={"result": result, **output},
            )

    def correct_result(
        self,
        context: RunContext,
        result: dict[str, Any],
        *,
        tracer: RunTracer | None = None,
    ) -> ToolResult:
        engine = self.correction_engine
        reader = self._progressive_cell_reader(context) if engine.mode != "off" else None
        with self._step(
            context,
            tracer,
            "correct_result",
            input={"mode": engine.mode, "rules": engine.active_rules, "verify": reader is not None},
        ) as (trace, active_tracer):
            outcome = engine.correct(result, cell_reader=reader)
            verification = outcome.verification
            read = verification.read if verification is not None else None
            warnings = list(outcome.rule_errors)
            usage: ProviderUsage | None = None
            if read is not None:
                warnings.extend(read.warnings)
                usage = ProviderUsage.from_usage(read.usage, provider=read.provider, model=read.model)
                _add_meta_tokens(outcome.result, read.usage)
                _add_meta_fallbacks(outcome.result, read.warnings)
            output = {
                "mode": outcome.mode,
                "corrections": len(outcome.corrections),
                "applied": outcome.applied_count,
                "verified_cells": len(verification.queried) if verification is not None else 0,
                "resolved_by_reread": len(verification.resolved) if verification is not None else 0,
            }
            trace.complete(output=output, warnings=warnings, usage=usage)
            return self._success(
                context,
                active_tracer,
                trace,
                data={"result": outcome.result, **output},
                warnings=warnings,
                usage=usage,
            )

    def _progressive_cell_reader(self, context: RunContext) -> CellReader | None:
        """Re-read doubtful progressive cells on the run's progressive_score crop, if enabled."""
        image_path = context.output_dir / "progressive_score.png"
        if not self.config.correction_verify or not image_path.exists():
            return None

        def read(cells: list[CellQuery]) -> CellReadResult:
            call = self.extractor.read_progressive_cells(image_path, cells_by_team_label(cells))
            return CellReadResult(
                readings=parse_cell_readings(call.value),
                usage=call.usage,
                provider=call.provider,
                model=call.model,
                warnings=[call.warning.to_dict()] if call.warning is not None else [],
            )

        return read

    def validate_result(
        self,
        context: RunContext,
        result: dict[str, Any],
        *,
        tracer: RunTracer | None = None,
    ) -> ToolResult:
        with self._step(
            context,
            tracer,
            "validate_result",
            input={"plugins": self.validation_engine.active_plugins},
        ) as (trace, active_tracer):
            validated = self.validation_engine.validate(result)
            warnings = validated.get("validation_warnings", [])
            output = {
                "match_status": validated.get("match_status"),
                "warnings": len(warnings),
            }
            trace.complete(output=output, warnings=warnings)
            return self._success(
                context,
                active_tracer,
                trace,
                data={"result": validated, **output},
                warnings=warnings,
            )

    def run_full_pipeline(
        self,
        image_path: Path,
        output_dir: Path | None = None,
        *,
        run_id: str | None = None,
        runs_dir: Path = Path("runs"),
        use_run_layout: bool = False,
        progress_callback: ProgressCallback | None = None,
    ) -> ToolResult:
        context = self.create_context(
            image_path,
            output_dir,
            run_id=run_id,
            runs_dir=runs_dir,
            use_run_layout=use_run_layout,
        )
        tracer = RunTracer(context)
        artifact_store = ArtifactStore(context) if context.layout == "run" else None
        run_artifacts: list[Artifact] = []
        if artifact_store:
            run_artifacts.append(artifact_store.copy_input())
        total_usage = TokenUsage()
        started = time.monotonic()

        _emit(progress_callback, "pipeline_start", context=context)
        _emit(progress_callback, "step_start", step="preprocess_sheet", context=context)
        preprocess = self.preprocess_sheet(context, tracer=tracer)
        _emit(progress_callback, "step_complete", step="preprocess_sheet", result=preprocess)
        if preprocess.usage:
            total_usage.add(TokenUsage.from_usage(preprocess.usage))
        processed_image = Path(preprocess.data["processed_image"])

        _emit(progress_callback, "step_start", step="detect_sections", context=context)
        detection = self.detect_sections(context, processed_image, tracer=tracer)
        _emit(progress_callback, "step_complete", step="detect_sections", result=detection)
        crop_usage = detection.usage
        if crop_usage:
            total_usage.add(TokenUsage.from_usage(crop_usage))

        _emit(progress_callback, "step_start", step="crop_team_fouls", context=context)
        fouls = self.crop_team_fouls(context, tracer=tracer)
        _emit(progress_callback, "step_complete", step="crop_team_fouls", result=fouls)
        fouls_usage = fouls.usage
        if fouls_usage:
            total_usage.add(TokenUsage.from_usage(fouls_usage))

        _emit(progress_callback, "step_start", step="enhance_sections", context=context)
        enhanced = self.enhance_sections(context, tracer=tracer)
        _emit(progress_callback, "step_complete", step="enhance_sections", result=enhanced)

        _emit(progress_callback, "step_start", step="extract_sections", context=context)
        extraction = self.extract_sections(context, tracer=tracer)
        _emit(progress_callback, "step_complete", step="extract_sections", result=extraction)
        extract_usage = extraction.usage
        if extract_usage:
            total_usage.add(TokenUsage.from_usage(extract_usage))

        elapsed_ms = int((time.monotonic() - started) * 1000)
        _emit(progress_callback, "step_start", step="build_final_output", context=context)
        built = self.build_final_output(
            context,
            extraction.data["extracted"],
            processing_time_ms=elapsed_ms,
            token_usage=total_usage,
            tracer=tracer,
        )
        result_payload = built.data["result"]
        if isinstance(result_payload, dict):
            meta = result_payload.setdefault("meta", {})
            if isinstance(meta, dict):
                if preprocess.data.get("used_fallback"):
                    meta["preprocess_fallback"] = True
                if crop_usage and crop_usage.provider and crop_usage.model:
                    meta["cropper"] = f"{crop_usage.provider}:{crop_usage.model}"
                provider_fallbacks = [
                    warning
                    for step_result in (preprocess, detection, fouls, extraction)
                    for warning in step_result.warnings
                    if isinstance(warning, dict)
                    and warning.get("type") == "provider_fallback"
                ]
                if provider_fallbacks:
                    meta["provider_fallbacks"] = provider_fallbacks
        _emit(progress_callback, "step_complete", step="build_final_output", result=built)
        _emit(progress_callback, "step_start", step="correct_result", context=context)
        corrected = self.correct_result(context, result_payload, tracer=tracer)
        _emit(progress_callback, "step_complete", step="correct_result", result=corrected)
        if corrected.usage:
            total_usage.add(TokenUsage.from_usage(corrected.usage))
        _emit(progress_callback, "step_start", step="validate_result", context=context)
        validated = self.validate_result(context, corrected.data["result"], tracer=tracer)
        _emit(progress_callback, "step_complete", step="validate_result", result=validated)
        result_artifact = artifact_store.write_result(validated.data["result"]) if artifact_store else None
        if result_artifact:
            run_artifacts.append(result_artifact)
        tracer.set_result_summary(
            {
                "match_status": validated.data["result"].get("match_status"),
                "validation_warnings": len(validated.data["result"].get("validation_warnings", [])),
                "total_tokens": validated.data["result"].get("meta", {}).get("total_tokens", 0),
                "result_path": context.result_path,
            }
        )
        tracer.set_run_artifacts(run_artifacts)
        tracer.write()
        if artifact_store:
            trace_artifact = artifact_store.add_file(
                context.trace_path,
                name="trace.json",
                kind="trace",
                mime_type="application/json",
            )
            run_artifacts.append(trace_artifact)

        _emit(progress_callback, "pipeline_complete", context=context, total_usage=total_usage)

        combined_usage = ProviderUsage.combine(
            [preprocess.usage, detection.usage, fouls.usage, extraction.usage, corrected.usage]
        )
        if combined_usage.provider is None:
            combined_usage = ProviderUsage.from_usage(
                total_usage,
                provider=self.config.extractor_provider,
                model=self.config.extractor_model,
            )

        return ToolResult(
            success=True,
            run_id=context.run_id,
            step="run_full_pipeline",
            status="completed",
            data={
                "result": validated.data["result"],
                "total_usage": total_usage,
                "context": context,
                "result_path": context.result_path,
                "trace_path": context.trace_path,
                "artifacts_dir": context.artifacts_dir,
            },
            artifacts=run_artifacts,
            warnings=validated.warnings,
            usage=combined_usage,
            trace=tracer.steps,
        )

    def _build_extractor(self, config: PipelineConfig) -> Extractor:
        section_providers = {}
        section_max_tokens = {}
        for section_name, override in config.section_overrides.items():
            api_key = config.get_override_api_key(override)
            kwargs = {}
            if override.reasoning and override.provider in ("openrouter", "gemini"):
                kwargs["reasoning"] = override.reasoning
            section_providers[section_name] = create_provider(
                override.provider,
                override.model,
                api_key,
                **kwargs,
            )
            if override.max_tokens is not None:
                section_max_tokens[section_name] = override.max_tokens

        extractor_kwargs: dict[str, Any] = {}
        if config.extractor_provider in ("openrouter", "gemini"):
            extractor_kwargs["reasoning"] = config.extractor_reasoning

        fallback = config.get_extractor_fallback()
        fallback_kwargs: dict[str, Any] = {}
        if fallback and fallback[0] in ("openrouter", "gemini") and fallback[3] is not None:
            fallback_kwargs["reasoning"] = fallback[3]

        extractor = Extractor.from_config(
            provider_type=config.extractor_provider,
            model_name=config.extractor_model,
            api_key=config.get_extractor_api_key(),
            fallback_provider_type=fallback[0] if fallback else None,
            fallback_model_name=fallback[1] if fallback else None,
            fallback_api_key=fallback[2] if fallback else None,
            fallback_kwargs=fallback_kwargs,
            **extractor_kwargs,
        )
        if section_providers:
            extractor.section_providers = section_providers
        if section_max_tokens:
            extractor.section_max_tokens = section_max_tokens
        return extractor

    @contextmanager
    def _step(
        self,
        context: RunContext,
        tracer: RunTracer | None,
        name: str,
        *,
        input: dict[str, Any] | None = None,
    ) -> Iterator[tuple[StepTrace, RunTracer]]:
        context.ensure_dirs()
        active_tracer = tracer or RunTracer(context)
        with active_tracer.step(name, input=input) as trace:
            yield trace, active_tracer
        if tracer is None:
            active_tracer.write()

    @staticmethod
    def _success(
        context: RunContext,
        tracer: RunTracer,
        trace: StepTrace,
        *,
        data: dict[str, Any],
        artifacts: list[Artifact] | None = None,
        warnings: list[dict[str, Any]] | None = None,
        usage: ProviderUsage | None = None,
    ) -> ToolResult:
        return ToolResult(
            success=True,
            run_id=context.run_id,
            step=trace.step,
            status=trace.status,
            data=data,
            section=trace.section,
            artifacts=artifacts or [],
            warnings=warnings or [],
            usage=usage,
            trace=tracer.steps,
        )


def _is_path_within(path: Path, parent: Path) -> bool:
    """Return True if ``path`` resolves inside ``parent``."""
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _add_meta_tokens(result: dict[str, Any], usage: TokenUsage) -> None:
    """Add a later model call's tokens to the totals reported in ``result.meta``."""
    meta = result.get("meta")
    if not isinstance(meta, dict):
        return
    for key, value in (
        ("input_tokens", usage.prompt_tokens),
        ("output_tokens", usage.completion_tokens),
        ("total_tokens", usage.total_tokens),
    ):
        meta[key] = int(meta.get(key) or 0) + value


def _add_meta_fallbacks(result: dict[str, Any], warnings: list[dict[str, Any]]) -> None:
    """Report provider fallbacks of a later model call in ``result.meta.provider_fallbacks``."""
    fallbacks = [w for w in warnings if isinstance(w, dict) and w.get("type") == "provider_fallback"]
    meta = result.get("meta")
    if fallbacks and isinstance(meta, dict):
        meta.setdefault("provider_fallbacks", []).extend(fallbacks)


def _emit(
    progress_callback: ProgressCallback | None,
    event: str,
    **payload: Any,
) -> None:
    if progress_callback:
        progress_callback(event, payload)

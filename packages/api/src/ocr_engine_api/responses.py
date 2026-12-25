from __future__ import annotations

from typing import Any

from ocr_engine_api.settings import get_api_settings


RUN_PATH_KEYS = {
    "runs_dir",
    "run_dir",
    "input_dir",
    "artifacts_dir",
    "raw_dir",
    "trace_path",
    "result_path",
}
ARTIFACT_PATH_KEYS = {"path"}
# Absolute paths that trace.json records in step inputs, outputs, and artifact metadata.
TRACE_PATH_KEYS = {"output_dir", "sections_dir", "image_path", "processed_image", "source_path"}
PRIVATE_KEYS = RUN_PATH_KEYS | ARTIFACT_PATH_KEYS | TRACE_PATH_KEYS


def sanitize_for_public_response(payload: Any) -> Any:
    """Remove filesystem paths and provider response bodies from API responses in production."""
    if not get_api_settings().is_production:
        return payload
    return _sanitize(payload)


def _sanitize(value: Any) -> Any:
    if isinstance(value, dict):
        run_id = value.get("run_id")
        sanitized: dict[str, Any] = {}
        for key, item in value.items():
            if key in PRIVATE_KEYS or (key == "input" and isinstance(item, str)):
                continue
            if key == "error" and isinstance(item, dict):
                item = _public_error(item)
            elif key == "details" and isinstance(item, dict):
                item = {name: detail for name, detail in item.items() if name != "response"}
            sanitized[key] = _sanitize(item)
        if isinstance(run_id, str) and run_id:
            sanitized.setdefault("links", run_links(run_id))
        return sanitized
    if isinstance(value, list):
        return [_sanitize(item) for item in value]
    return value


def _public_error(error: dict[str, Any]) -> dict[str, Any]:
    """Drop the raw text of unexpected exceptions, which may hold host paths."""
    if "type" in error and error.get("code") == "INTERNAL_SERVER_ERROR":
        return {**error, "message": "Unexpected error"}
    return error


def run_links(run_id: str) -> dict[str, str]:
    return {
        "run": f"/v1/runs/{run_id}",
        "result": f"/v1/runs/{run_id}/result",
        "trace": f"/v1/runs/{run_id}/trace",
        "artifacts": f"/v1/runs/{run_id}/artifacts",
    }

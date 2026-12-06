"""
Correction Engine — runs the ordered correction rules on a built result.

Runs between output building and validation. In ``apply`` mode
high-confidence values replace the extracted ones and derived scoring
(periods, per-player quarter breakdown) is recomputed; medium/low findings
are listed as suggestions. In ``suggest`` mode the result is left untouched.
Every mode lists its findings in ``result["corrections"]``.

With a ``cell_reader``, progressive-score alternatives that each reconcile a
team are settled by one targeted re-read (see ``verification``). When the
re-read settles one, the rules run once more over the repaired data, because
rules such as the box-score rebuild only trust a progressive score that agrees
with the footer.
"""
from __future__ import annotations

import copy
import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, get_args

from ..output_builder import refresh_derived_scoring
from ..types import CorrectionMode
from .base import Correction, CorrectionRule
from .rules import default_rules
from .verification import CellReader, VerificationOutcome, verify_with_reread

_CORRECTION_MODES: frozenset[str] = frozenset(get_args(CorrectionMode))


@dataclass
class CorrectionOutcome:
    """Result of one correction pass."""

    result: dict[str, Any]
    mode: CorrectionMode
    corrections: list[Correction] = field(default_factory=list)
    rule_errors: list[dict[str, Any]] = field(default_factory=list)
    verification: VerificationOutcome | None = None

    @property
    def applied_count(self) -> int:
        return sum(1 for correction in self.corrections if correction.applied)


class CorrectionEngine:
    """
    Runs correction rules against a built result.

    Usage:
        engine = CorrectionEngine(mode="apply")
        outcome = engine.correct(result)
        corrected = outcome.result
    """

    def __init__(
        self,
        mode: CorrectionMode = "apply",
        rules: Sequence[CorrectionRule] | None = None,
    ) -> None:
        if mode not in _CORRECTION_MODES:
            raise ValueError(f"correction mode must be one of: {', '.join(sorted(_CORRECTION_MODES))}")
        self.mode: CorrectionMode = mode
        self._rules: list[CorrectionRule] = list(rules) if rules is not None else default_rules()

    @property
    def active_rules(self) -> list[str]:
        """Names of the rules that run in the current mode."""
        return [] if self.mode == "off" else [rule.name for rule in self._rules]

    def correct(
        self,
        data: dict[str, Any],
        *,
        cell_reader: CellReader | None = None,
    ) -> CorrectionOutcome:
        """Run every rule and return the (possibly corrected) result.

        Each rule works on its own copy, kept only when the rule reports a
        high-confidence correction, so a rule that fails or only suggests leaves
        no changes behind; a failure is reported in ``rule_errors``. When
        ``cell_reader`` is given, remaining progressive alternatives may be
        settled by re-reading their cells; a failed re-read is reported in
        ``rule_errors`` too. A settled alternative triggers one more pass of the
        rules, which adds only findings not already listed.
        """
        corrections: list[Correction] = []
        rule_errors: list[dict[str, Any]] = []
        verification: VerificationOutcome | None = None
        result = data

        if self.mode != "off":
            working = self._run_rules(copy.deepcopy(data), corrections, rule_errors)

            if cell_reader is not None:
                verification = verify_with_reread(working, corrections, cell_reader)
                corrections = list(verification.corrections)
                if verification.error is not None:
                    rule_errors.append(verification.error)
                if verification.resolved:
                    working = self._follow_up(working, corrections, rule_errors)

            if self.mode == "apply":
                for correction in corrections:
                    correction.applied = correction.confidence == "high"
                if any(correction.applied for correction in corrections):
                    refresh_derived_scoring(working)
                    result = working

        result["corrections"] = [correction.to_dict() for correction in corrections]
        meta = result.setdefault("meta", {})
        if isinstance(meta, dict):
            meta["correction_mode"] = self.mode
            summary = verification.summary() if verification is not None else None
            if summary is not None:
                meta["correction_verification"] = summary

        return CorrectionOutcome(
            result=result,
            mode=self.mode,
            corrections=corrections,
            rule_errors=rule_errors,
            verification=verification,
        )

    def _run_rules(
        self,
        working: dict[str, Any],
        corrections: list[Correction],
        rule_errors: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Run every rule in order, extend the lists in place, and return the updated copy."""
        for rule in self._rules:
            attempt = copy.deepcopy(working)
            try:
                found = rule.apply(attempt)
            except Exception as exc:  # a broken rule must not break the run
                rule_errors.append(
                    {
                        "type": "correction_rule_error",
                        "rule": rule.name,
                        "message": f"Correction rule '{rule.name}' failed: {exc}",
                    }
                )
                continue
            if any(correction.confidence == "high" for correction in found):
                working = attempt
            corrections.extend(found)
        return working

    def _follow_up(
        self,
        working: dict[str, Any],
        corrections: list[Correction],
        rule_errors: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Run the rules again after a re-read repaired a progressive score.

        Findings already listed are not repeated, except that a ``high`` one
        replaces the suggestion it confirms; new findings are marked with
        ``evidence["after_reread"]``. Errors already reported are not repeated.
        """
        found: list[Correction] = []
        errors: list[dict[str, Any]] = []
        working = self._run_rules(working, found, errors)
        listed = {_finding_key(correction): index for index, correction in enumerate(corrections)}
        for correction in found:
            index = listed.get(_finding_key(correction))
            if index is None:
                correction.evidence = {**correction.evidence, "after_reread": True}
                listed[_finding_key(correction)] = len(corrections)
                corrections.append(correction)
            elif correction.confidence == "high" and corrections[index].confidence != "high":
                correction.evidence = {**correction.evidence, "after_reread": True}
                corrections[index] = correction
        rule_errors.extend(error for error in errors if error not in rule_errors)
        return working


def _finding_key(correction: Correction) -> tuple[str, str, str]:
    """Identity of a finding across passes: the rule, the field, and the value it proposes."""
    return correction.rule, correction.field, json.dumps(correction.corrected, sort_keys=True, default=str)

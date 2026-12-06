"""
Correction Engine — runs the ordered correction rules on a built result.

Runs between output building and validation. In ``apply`` mode the inferred
values replace the extracted ones and derived scoring (periods, per-player
quarter breakdown) is recomputed; in ``suggest`` mode the result is left
untouched. Both modes list every correction in ``result["corrections"]``.
"""
from __future__ import annotations

import copy
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, get_args

from ..output_builder import refresh_derived_scoring
from ..types import CorrectionMode
from .base import Correction, CorrectionRule
from .rules import default_rules

_CORRECTION_MODES: frozenset[str] = frozenset(get_args(CorrectionMode))


@dataclass
class CorrectionOutcome:
    """Result of one correction pass."""

    result: dict[str, Any]
    mode: CorrectionMode
    corrections: list[Correction] = field(default_factory=list)
    rule_errors: list[dict[str, Any]] = field(default_factory=list)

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

    def correct(self, data: dict[str, Any]) -> CorrectionOutcome:
        """Run every rule and return the (possibly corrected) result.

        Each rule works on its own copy, so a rule that fails leaves no partial
        changes behind; its error is reported in ``rule_errors``.
        """
        corrections: list[Correction] = []
        rule_errors: list[dict[str, Any]] = []
        result = data

        if self.mode != "off":
            working = copy.deepcopy(data)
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
                working = attempt
                corrections.extend(found)

            if self.mode == "apply" and corrections:
                refresh_derived_scoring(working)
                for correction in corrections:
                    correction.applied = True
                result = working

        result["corrections"] = [correction.to_dict() for correction in corrections]
        meta = result.setdefault("meta", {})
        if isinstance(meta, dict):
            meta["correction_mode"] = self.mode

        return CorrectionOutcome(
            result=result,
            mode=self.mode,
            corrections=corrections,
            rule_errors=rule_errors,
        )

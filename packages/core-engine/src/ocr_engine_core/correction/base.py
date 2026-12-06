"""
Base types for the cross-section correction phase.

A correction rule infers a missing or misread field from other sections of the
scoresheet that agree with each other. Rules only act when the evidence points
to exactly one answer; anything ambiguous is left to the validation warnings.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Literal

CorrectionConfidence = Literal["high", "medium", "low"]


@dataclass
class Correction:
    """One inferred change to the extracted result, with its original reading kept."""

    rule: str
    field: str
    original: Any
    corrected: Any
    message: str
    confidence: CorrectionConfidence = "high"
    evidence: dict[str, Any] = field(default_factory=dict)
    applied: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule": self.rule,
            "field": self.field,
            "original": self.original,
            "corrected": self.corrected,
            "applied": self.applied,
            "confidence": self.confidence,
            "message": self.message,
            "evidence": self.evidence,
        }


class CorrectionRule(ABC):
    """
    Base class for correction rules.

    Every rule must define:
    - name: unique identifier, reported in ``Correction.rule``
    - description: human-readable description
    - apply(data): mutates ``data`` in place and returns the corrections it made
    """

    name: str
    description: str

    @abstractmethod
    def apply(self, data: dict[str, Any]) -> list[Correction]:
        """Write inferred values into ``data`` and return one ``Correction`` per change."""
        ...

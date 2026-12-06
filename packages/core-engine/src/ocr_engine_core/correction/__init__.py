"""
Cross-section correction for FIBA scoresheet OCR.

Infers missing or misread fields from other sections that agree with each
other (for example, per-player shot counts from a progressive score that
matches the footer). Runs after output building and before validation.

Architecture:
- base: Correction record and CorrectionRule contract
- evidence: read-only section accessors and cross-section agreement checks
- rules: footer and player-row rules, plus default_rules() execution order
- progressive_rules: progressive-score repairs (running scores, mark owners, missing marks)
- engine: CorrectionEngine (modes: off | suggest | apply)
"""
from .base import Correction, CorrectionConfidence, CorrectionRule
from .engine import CorrectionEngine, CorrectionOutcome
from .progressive_rules import (
    ProgressiveMissingMarkRule,
    ProgressivePlayerRule,
    ProgressiveRunningScoreRule,
)
from .rules import (
    BoxScoreFromProgressiveRule,
    EnteredFromActivityRule,
    FinalScoreConsensusRule,
    QuarterFromFinalScoreRule,
    RosterNumberFromProgressiveRule,
    WinnerFromFinalScoreRule,
    default_rules,
)

__all__ = [
    "BoxScoreFromProgressiveRule",
    "Correction",
    "CorrectionConfidence",
    "CorrectionEngine",
    "CorrectionOutcome",
    "CorrectionRule",
    "EnteredFromActivityRule",
    "FinalScoreConsensusRule",
    "ProgressiveMissingMarkRule",
    "ProgressivePlayerRule",
    "ProgressiveRunningScoreRule",
    "QuarterFromFinalScoreRule",
    "RosterNumberFromProgressiveRule",
    "WinnerFromFinalScoreRule",
    "default_rules",
]

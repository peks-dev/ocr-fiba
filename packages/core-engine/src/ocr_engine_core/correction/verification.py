"""
Targeted re-reading of doubtful progressive-score cells.

The progressive rules can leave a team with ``medium``/``low`` alternatives
(for example, two positions where a missing mark fits). When every one of
those alternatives would reconcile the team on its own — valid 1..3 point
steps, agreement with the footer, and every player's marks equal to the box
score — a single model call re-reads only the cells they touch: is the cell
marked, and which jersey number is written next to it.

An alternative is chosen only when it is the one whose predicted cells agree
with every reading; a predicted mark agrees only when the model reads it with
the predicted jersey number, which guards against reading the other team's
column. It then becomes a ``high`` correction (patched into the
data it was verified on) and the other alternatives of that team are dropped.
Any other outcome — no answer, a failed call, zero or several agreeing
alternatives — leaves the suggestions unchanged.
"""
from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from ..providers.base import TokenUsage
from ..quarter_breakdown import coerce_int, normalize_jersey_number
from .base import Correction
from .evidence import (
    TEAM_KEYS,
    final_score,
    footer_section,
    players_match_progressive,
    running_score_values,
    scores_fit_footer,
    sum_player_points,
    team_events,
    team_players,
)

# Alternatives per team that may be settled with one re-read; past it nothing is asked.
MAX_VERIFIED_OPTIONS = 6

TEAM_LABELS: dict[str, str] = {"team_a": "A", "team_b": "B"}
_LABEL_TEAMS: dict[str, str] = {label: team for team, label in TEAM_LABELS.items()}
_OPTION_SUFFIX = re.compile(r"\s*\(option \d+ of \d+\)\.?$")


@dataclass(frozen=True)
class CellQuery:
    """One progressive-score cell to re-read: a team's pre-printed running score."""

    team_key: str
    running_score: int


@dataclass(frozen=True)
class CellReading:
    """What the model saw in one cell."""

    team_key: str
    running_score: int
    marked: bool
    player_number: str | None = None


@dataclass
class CellReadResult:
    """Readings returned by a ``CellReader`` plus the cost of the call."""

    readings: list[CellReading]
    usage: TokenUsage = field(default_factory=TokenUsage)
    provider: str | None = None
    model: str | None = None
    warnings: list[dict[str, Any]] = field(default_factory=list)


CellReader = Callable[[list[CellQuery]], CellReadResult]


@dataclass
class VerificationOutcome:
    """Result of one re-read pass over the correction list."""

    corrections: list[Correction]
    queried: list[CellQuery] = field(default_factory=list)
    resolved: list[Correction] = field(default_factory=list)
    read: CellReadResult | None = None
    error: dict[str, Any] | None = None

    def summary(self) -> dict[str, Any] | None:
        """Compact record for ``result.meta``; None when no call was made."""
        if not self.queried:
            return None
        summary: dict[str, Any] = {
            "cells": len(self.queried),
            "resolved": len(self.resolved),
        }
        if self.read is not None:
            summary["provider"] = self.read.provider
            summary["model"] = self.read.model
        if self.error is not None:
            summary["error"] = self.error["message"]
        return summary


def cells_by_team_label(cells: list[CellQuery]) -> dict[str, list[int]]:
    """Group cell queries by the team label printed on the sheet ("A" or "B")."""
    grouped: dict[str, list[int]] = {}
    for cell in cells:
        grouped.setdefault(TEAM_LABELS[cell.team_key], []).append(cell.running_score)
    return grouped


def parse_cell_readings(payload: Any) -> list[CellReading]:
    """Turn a ``progressive_cells`` model answer into readings, skipping malformed items."""
    items = payload.get("cells") if isinstance(payload, dict) else None
    readings: list[CellReading] = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict):
            continue
        team_key = _LABEL_TEAMS.get(str(item.get("team", "")).strip().upper())
        score = coerce_int(item.get("running_score"))
        marked = item.get("marked")
        if team_key is None or score is None or not isinstance(marked, bool):
            continue
        number = normalize_jersey_number(item.get("player_number")) if marked else None
        readings.append(CellReading(team_key, score, marked, number))
    return readings


def verify_with_reread(
    data: dict[str, Any],
    corrections: list[Correction],
    reader: CellReader,
) -> VerificationOutcome:
    """Settle progressive alternatives with one targeted re-read.

    ``data`` is the working copy the corrections were found on; a resolved
    alternative is patched into it. ``corrections`` is not modified: the
    returned outcome carries the updated list.
    """
    candidates = {
        team_key: options
        for team_key in TEAM_KEYS
        if 0 < len(options := _reconciling_options(data, team_key, corrections)) <= MAX_VERIFIED_OPTIONS
    }
    if not candidates:
        return VerificationOutcome(corrections=list(corrections))

    cells = {team_key: _cells(options) for team_key, options in candidates.items()}
    queried = [CellQuery(team_key, score) for team_key, scores in cells.items() for score in scores]
    try:
        read = reader(queried)
    except Exception as exc:  # a failed re-read must not break the run
        return VerificationOutcome(
            corrections=list(corrections),
            queried=queried,
            error={
                "type": "correction_verification_error",
                "message": f"Progressive cell re-read failed: {exc}",
            },
        )

    readings = _index_readings(read.readings)
    resolved: list[Correction] = []
    replaced: dict[int, Correction] = {}
    dropped: set[int] = set()
    for team_key, options in candidates.items():
        agreeing = [
            (correction, trial)
            for correction, trial in options
            if _agrees(trial, cells[team_key], readings, team_key)
        ]
        if len(agreeing) != 1:
            continue
        chosen, trial = agreeing[0]
        team_suggestions = [
            c for c in corrections
            if c.confidence != "high" and c.evidence.get("team") == team_key and "operation" in c.evidence
        ]
        upgraded = _upgrade(chosen, team_key, cells[team_key], readings, team_suggestions, read)
        _replace_events(data, team_key, trial)
        resolved.append(upgraded)
        replaced[id(chosen)] = upgraded
        dropped.update(id(c) for c in team_suggestions if c is not chosen)

    updated = [replaced.get(id(c), c) for c in corrections if id(c) not in dropped]
    return VerificationOutcome(corrections=updated, queried=queried, resolved=resolved, read=read)


# ---------------------------------------------------------------------------
# Alternatives and predictions
# ---------------------------------------------------------------------------

def _apply_option(events: list[Any], correction: Correction) -> list[dict[str, Any]] | None:
    """The team's events with one alternative applied, or None if it cannot be applied."""
    if not all(isinstance(e, dict) for e in events):
        return None
    trial = [dict(e) for e in events]
    evidence = correction.evidence
    operation = evidence.get("operation")
    if operation == "insert_mark":
        index = evidence.get("insert_index")
        corrected = correction.corrected
        if not isinstance(index, int) or not 0 <= index <= len(trial) or not isinstance(corrected, dict):
            return None
        trial.insert(index, {"player_number": corrected.get("player_number"), "running_score": corrected.get("running_score")})
        return trial
    index = evidence.get("event_index")
    if not isinstance(index, int) or not 0 <= index < len(trial):
        return None
    if operation == "set_running_score":
        trial[index]["running_score"] = correction.corrected
    elif operation == "set_player_number":
        trial[index]["player_number"] = correction.corrected
    else:
        return None
    return trial


def _reconciling_options(
    data: dict[str, Any],
    team_key: str,
    corrections: list[Correction],
) -> list[tuple[Correction, list[dict[str, Any]]]]:
    """Suggested alternatives for a team that each reconcile the team on their own."""
    events = team_events(data, team_key)
    players = team_players(data, team_key)
    footer = footer_section(data)
    final = final_score(footer, team_key)
    box_score_verified = final is not None and sum_player_points(players) == final
    options: list[tuple[Correction, list[dict[str, Any]]]] = []
    for correction in corrections:
        if correction.confidence == "high" or correction.evidence.get("team") != team_key:
            continue
        trial = _apply_option(events, correction)
        if trial is None or not scores_fit_footer(running_score_values(trial), footer, team_key):
            continue
        if box_score_verified and not players_match_progressive(players, trial):
            continue
        options.append((correction, trial))
    return options


def _cell_score(correction: Correction, trial: list[dict[str, Any]]) -> int | None:
    """The running score of the cell an alternative changes."""
    operation = correction.evidence.get("operation")
    if operation == "insert_mark":
        corrected = correction.corrected
        return coerce_int(corrected.get("running_score")) if isinstance(corrected, dict) else None
    if operation == "set_running_score":
        return coerce_int(correction.corrected)
    index = correction.evidence["event_index"]
    return coerce_int(trial[index].get("running_score"))


def _cells(options: list[tuple[Correction, list[dict[str, Any]]]]) -> list[int]:
    """Cells to re-read for one team: every cell one of its alternatives changes."""
    scores = {_cell_score(correction, trial) for correction, trial in options}
    return sorted(score for score in scores if score is not None)


def _predict(trial: list[dict[str, Any]], score: int) -> tuple[bool, str | None]:
    for event in trial:
        if coerce_int(event.get("running_score")) == score:
            return True, normalize_jersey_number(event.get("player_number"))
    return False, None


def _index_readings(readings: list[CellReading]) -> dict[tuple[str, int], CellReading]:
    """Readings by cell; a cell read twice with different answers counts as unread."""
    indexed: dict[tuple[str, int], CellReading] = {}
    conflicting: set[tuple[str, int]] = set()
    for reading in readings:
        key = (reading.team_key, reading.running_score)
        if key in indexed and indexed[key] != reading:
            conflicting.add(key)
        indexed.setdefault(key, reading)
    for key in conflicting:
        del indexed[key]
    return indexed


def _agrees(
    trial: list[dict[str, Any]],
    cells: list[int],
    readings: dict[tuple[str, int], CellReading],
    team_key: str,
) -> bool:
    """True when every re-read cell matches what the alternative predicts.

    A predicted mark with a known number needs that number in the reading; an
    unreadable number does not confirm it.
    """
    for score in cells:
        reading = readings.get((team_key, score))
        if reading is None:
            return False
        marked, number = _predict(trial, score)
        if reading.marked != marked:
            return False
        if marked and number is not None and reading.player_number != number:
            return False
    return True


def _replace_events(data: dict[str, Any], team_key: str, trial: list[dict[str, Any]]) -> None:
    progressive = data.get("progressive_score")
    if isinstance(progressive, dict):
        progressive[team_key] = trial


def _describe(reading: CellReading | None, score: int) -> str:
    if reading is None:
        return f"{score} unread"
    if not reading.marked:
        return f"{score} not marked"
    return f"{score} marked" + (f" by #{reading.player_number}" if reading.player_number else "")


def _upgrade(
    chosen: Correction,
    team_key: str,
    cells: list[int],
    readings: dict[tuple[str, int], CellReading],
    team_suggestions: list[Correction],
    read: CellReadResult,
) -> Correction:
    """The chosen alternative as a ``high`` correction carrying the re-read as evidence."""
    seen = "; ".join(_describe(readings.get((team_key, score)), score) for score in cells)
    message = _OPTION_SUFFIX.sub(".", chosen.message)
    message = f"{message} Confirmed by re-reading {TEAM_LABELS[team_key]}-column cells of the progressive score ({seen})."
    evidence = dict(chosen.evidence)
    evidence["verification"] = {
        "method": "progressive_cell_reread",
        "previous_confidence": chosen.confidence,
        "cells": [
            {
                "running_score": score,
                "marked": readings[(team_key, score)].marked,
                "player_number": readings[(team_key, score)].player_number,
            }
            for score in cells
        ],
        "rejected": [
            {"rule": c.rule, "field": c.field, "corrected": c.corrected}
            for c in team_suggestions
            if c is not chosen
        ],
        "provider": read.provider,
        "model": read.model,
    }
    return Correction(
        rule=chosen.rule,
        field=chosen.field,
        original=chosen.original,
        corrected=chosen.corrected,
        message=message,
        confidence="high",
        evidence=evidence,
    )

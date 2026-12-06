"""
Progressive-score correction rules.

These repair the progressive score using its own neighbouring marks, the
footer, and a box score whose player points already add up to the final
score. A repair is written (confidence ``high``) only when it is the single
change that makes every player's marks match the box score. Otherwise it is
listed without touching the data: ``medium`` for a single candidate the box
score cannot confirm, ``low`` for one of several alternatives.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from ..quarter_breakdown import extract_player_shot_counts, normalize_jersey_number
from .base import Correction, CorrectionConfidence, CorrectionRule
from .evidence import (
    TEAM_KEYS,
    final_score,
    footer_section,
    player_label,
    players_match_progressive,
    running_score_values,
    scores_fit_footer,
    steps_valid,
    sum_player_points,
    team_events,
    team_players,
    unique_roster,
    valid_running_scores,
)

# Ambiguous repairs are listed as alternatives only up to this count; past it nothing is listed.
MAX_ALTERNATIVES = 5


def _verified_final(data: dict[str, Any], team_key: str) -> int | None:
    """The team's final score when player points add up to it, else None."""
    final = final_score(footer_section(data), team_key)
    if final is None or sum_player_points(team_players(data, team_key)) != final:
        return None
    return final


def _replacement_values(scores: list[int | None], index: int) -> list[int]:
    """Values for mark ``index`` that keep both of its steps at 1..3 points."""
    previous = 0 if index == 0 else scores[index - 1]
    if previous is None:
        return []
    has_next = index + 1 < len(scores)
    following = scores[index + 1] if has_next else None
    if has_next and following is None:
        return []
    low, high = previous + 1, previous + 3
    if following is not None:
        low, high = max(low, following - 3), min(high, following - 1)
    return [value for value in range(low, high + 1) if value != scores[index]]


def _with_score(events: list[Any], index: int, value: int) -> list[Any]:
    trial = list(events)
    trial[index] = {**events[index], "running_score": value}
    return trial


def _mark_number(event: dict[str, Any]) -> str:
    return normalize_jersey_number(event.get("player_number")) or "?"


class ProgressiveRunningScoreRule(CorrectionRule):
    """Fix one misread running score that breaks the 1..3 point steps.

    Candidates are values for a single mark that make every step valid and fit
    the footer (last mark = final score, every quarter-end score marked). The
    box score then confirms the one that makes every player's marks match.
    """

    name = "progressive_running_score_from_neighbors"
    description = "Fix one misread progressive running score from its neighbouring marks, the footer, and the box score"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        corrections: list[Correction] = []
        footer = footer_section(data)
        for team_key in TEAM_KEYS:
            events = team_events(data, team_key)
            if not events or not all(isinstance(e, dict) for e in events):
                continue
            scores = running_score_values(events)
            if steps_valid(scores):
                continue

            candidates = [
                (index, value)
                for index in range(len(scores))
                for value in _replacement_values(scores, index)
                if scores_fit_footer([*scores[:index], value, *scores[index + 1:]], footer, team_key)
            ]
            if not candidates:
                continue
            players = team_players(data, team_key)
            confirmed = []
            if _verified_final(data, team_key) is not None:
                confirmed = [
                    (index, value)
                    for index, value in candidates
                    if players_match_progressive(players, _with_score(events, index, value))
                ]

            confidence: CorrectionConfidence
            if len(confirmed) == 1:
                chosen, confidence = confirmed, "high"
            elif len(candidates) == 1:
                chosen, confidence = candidates, "medium"
            elif 1 < len(confirmed or candidates) <= MAX_ALTERNATIVES:
                chosen, confidence = confirmed or candidates, "low"
            else:
                continue

            for option, (index, value) in enumerate(chosen, start=1):
                event = events[index]
                original = event.get("running_score")
                previous = 0 if index == 0 else scores[index - 1]
                following = scores[index + 1] if index + 1 < len(scores) else None
                window = f"after {previous}" + (f" and before {following}" if following is not None else "")
                where = f"Running score of {team_key} mark {index} (#{_mark_number(event)}, read {original})"
                if confidence == "high":
                    event["running_score"] = value
                    message = (
                        f"{where} set to {value}: the only value {window} that keeps steps at 1-3 points, "
                        f"fits the footer, and makes every player's marks match the box score."
                    )
                elif confidence == "medium":
                    message = (
                        f"{where} is probably {value}: the only value {window} that keeps steps at 1-3 points "
                        f"and fits the footer; the box score cannot confirm it."
                    )
                else:
                    message = f"{where} could be {value} (option {option} of {len(chosen)})."
                corrections.append(
                    Correction(
                        rule=self.name,
                        field=f"progressive_score.{team_key}[{index}].running_score",
                        original=original,
                        corrected=value,
                        message=message,
                        confidence=confidence,
                        evidence={
                            "team": team_key,
                            "operation": "set_running_score",
                            "event_index": index,
                            "previous_mark": previous,
                            "next_mark": following,
                            "confirmed_by_box_score": (index, value) in confirmed,
                            "option": option,
                            "options": len(chosen),
                        },
                    )
                )
        return corrections


class ProgressivePlayerRule(CorrectionRule):
    """Give unreadable or misattributed progressive marks to the player the box score says lacks them.

    Works per shot value (1, 2, 3) on a team whose player points add up to the
    final score and whose marks reach it with valid steps. Marks with an
    unreadable number, and marks of players credited with more shots of that
    value than their box score, must go to players credited with fewer. When
    exactly one player lacks shots of that value and every mark to move is
    determined, the marks are reassigned; otherwise each possible move is
    listed as a ``low`` alternative.
    """

    name = "progressive_player_from_box_score"
    description = "Assign unreadable or misattributed progressive marks to the player whose box score lacks them"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        corrections: list[Correction] = []
        for team_key in TEAM_KEYS:
            final = _verified_final(data, team_key)
            events = team_events(data, team_key)
            players = team_players(data, team_key)
            if final is None or not events:
                continue
            scores = valid_running_scores(events)
            roster = unique_roster(players)
            if not scores or scores[-1] != final or roster is None:
                continue
            numbers = [normalize_jersey_number(e.get("player_number")) for e in events]
            if any(number is not None and number not in roster for number in numbers):
                continue  # unknown numbers are left to roster_number_from_progressive
            points = [score - previous for score, previous in zip(scores, [0, *scores[:-1]])]
            table = {
                number: extract_player_shot_counts(players[idx].get("points"))
                for number, idx in roster.items()
            }
            for shot in (1, 2, 3):
                corrections.extend(
                    self._reassign(team_key, shot, events, players, roster, table, numbers, points)
                )
        return corrections

    def _reassign(
        self,
        team_key: str,
        shot: int,
        events: list[Any],
        players: list[Any],
        roster: dict[str, int],
        table: dict[str, tuple[int, int, int]],
        numbers: list[str | None],
        points: list[int],
    ) -> list[Correction]:
        credited = Counter(n for n, p in zip(numbers, points) if p == shot and n is not None)
        deficit = {number: table[number][shot - 1] - credited.get(number, 0) for number in roster}
        unreadable = [i for i, (n, p) in enumerate(zip(numbers, points)) if p == shot and n is None]
        receivers = [number for number, missing in deficit.items() if missing > 0]
        surplus = {number: -missing for number, missing in deficit.items() if missing < 0}
        if not unreadable and not surplus:
            return []
        if len(unreadable) + sum(surplus.values()) != sum(deficit[number] for number in receivers):
            return []  # moving marks alone cannot reconcile this shot value

        must_move = list(unreadable)
        may_move: list[int] = []
        for number, extra in surplus.items():
            own = [i for i, (n, p) in enumerate(zip(numbers, points)) if n == number and p == shot]
            (must_move if extra == len(own) else may_move).extend(own)

        if len(receivers) == 1 and not may_move:
            moves = [(index, receivers[0]) for index in sorted(must_move)]
            confidence: CorrectionConfidence = "high"
        else:
            moves = [(index, receiver) for index in sorted(must_move + may_move) for receiver in receivers]
            if len(moves) > MAX_ALTERNATIVES:
                return []
            confidence = "low"

        corrections: list[Correction] = []
        for option, (index, receiver) in enumerate(moves, start=1):
            event = events[index]
            original = event.get("player_number")
            label = player_label(players[roster[receiver]])
            mark = f"Progressive mark {index} of {team_key} ({shot} pt at {event.get('running_score')})"
            if confidence == "high":
                event["player_number"] = receiver
                reason = (
                    "its number was unreadable"
                    if numbers[index] is None
                    else f"#{numbers[index]} has more {shot}-point marks than its box score"
                )
                message = (
                    f"{mark} assigned to {label}: {reason}, and {label} is the only player "
                    f"whose box score lacks {shot}-point shots."
                )
            else:
                read = f"#{numbers[index]}" if numbers[index] is not None else "unreadable"
                message = f"{mark}, read {read}, may belong to {label} (option {option} of {len(moves)})."
            corrections.append(
                Correction(
                    rule=self.name,
                    field=f"progressive_score.{team_key}[{index}].player_number",
                    original=original,
                    corrected=receiver,
                    message=message,
                    confidence=confidence,
                    evidence={
                        "team": team_key,
                        "operation": "set_player_number",
                        "event_index": index,
                        "shot_points": shot,
                        "player_index": roster[receiver],
                        "option": option,
                        "options": len(moves),
                    },
                )
            )
        return corrections


class ProgressiveMissingMarkRule(CorrectionRule):
    """Suggest a progressive mark that the box score shows is missing.

    Tries inserting one mark (any player, any position, 1..3 points) so that
    steps stay valid, the sequence fits the footer, and every player's marks
    match the box score. Inserted marks are never written: a single fit is a
    ``medium`` suggestion, several fits are ``low`` alternatives.
    """

    name = "progressive_missing_mark_from_box_score"
    description = "Suggest a progressive mark that the box score shows is missing"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        corrections: list[Correction] = []
        footer = footer_section(data)
        for team_key in TEAM_KEYS:
            final = _verified_final(data, team_key)
            events = team_events(data, team_key)
            players = team_players(data, team_key)
            if final is None or not events or not all(isinstance(e, dict) for e in events):
                continue
            scores = running_score_values(events)
            roster = unique_roster(players)
            numbers = [normalize_jersey_number(e.get("player_number")) for e in events]
            if (
                any(score is None for score in scores)
                or roster is None
                or any(number is None or number not in roster for number in numbers)
            ):
                continue
            if scores_fit_footer(scores, footer, team_key) and players_match_progressive(players, events):
                continue

            hits = self._fits(scores, events, players, roster, footer, team_key, final)
            if not hits or len(hits) > MAX_ALTERNATIVES:
                continue
            confidence: CorrectionConfidence = "medium" if len(hits) == 1 else "low"
            for option, (index, value, number) in enumerate(hits, start=1):
                previous = scores[index - 1] if index > 0 else 0
                label = player_label(players[roster[number]])
                message = (
                    f"A progressive mark seems to be missing for {team_key}: {label} scoring "
                    f"{value - previous} at {value}"
                )
                following_mark = None
                if index < len(scores):
                    following = scores[index]
                    following_mark = {
                        "index": index,
                        "player_number": numbers[index],
                        "running_score": following,
                        "points_before": following - previous,
                        "points_after": following - value,
                    }
                    message += (
                        f", before mark {index} (#{numbers[index]}), which becomes a "
                        f"{following - value}-pointer"
                    )
                message += (
                    "; it is the only mark that makes every player's marks match the box score."
                    if confidence == "medium"
                    else f" (option {option} of {len(hits)})."
                )
                corrections.append(
                    Correction(
                        rule=self.name,
                        field=f"progressive_score.{team_key}[{index}]",
                        original=None,
                        corrected={"player_number": number, "running_score": value},
                        message=message,
                        confidence=confidence,
                        evidence={
                            "team": team_key,
                            "operation": "insert_mark",
                            "insert_index": index,
                            "points": value - previous,
                            "following_mark": following_mark,
                            "option": option,
                            "options": len(hits),
                        },
                    )
                )
        return corrections

    @staticmethod
    def _fits(
        scores: list[int | None],
        events: list[Any],
        players: list[Any],
        roster: dict[str, int],
        footer: dict[str, Any],
        team_key: str,
        final: int,
    ) -> list[tuple[int, int, str]]:
        previous_scores = [0, *scores[:-1]]
        broken_steps = {
            i for i, (previous, score) in enumerate(zip(previous_scores, scores))
            if score is None or previous is None or not 1 <= score - previous <= 3
        }
        hits: list[tuple[int, int, str]] = []
        for index in range(len(scores) + 1):
            if broken_steps - {index}:
                continue  # one inserted mark only repairs the step into mark ``index``
            previous = scores[index - 1] if index > 0 else 0
            if previous is None:
                continue
            if index < len(scores):
                following = scores[index]
                if following is None:
                    continue
                values = list(range(max(previous + 1, following - 3), min(previous + 3, following - 1) + 1))
            else:
                values = [final] if 1 <= final - previous <= 3 else []
            for value in values:
                if not scores_fit_footer([*scores[:index], value, *scores[index:]], footer, team_key):
                    continue
                for number in roster:
                    trial = [*events[:index], {"player_number": number, "running_score": value}, *events[index:]]
                    if players_match_progressive(players, trial):
                        hits.append((index, value, number))
        return hits

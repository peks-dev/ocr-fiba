"""
Built-in correction rules — deterministic cross-section inferences.

Each rule writes a value only when other sections that agree with each other
point to exactly one answer. Rules run in order: footer totals first (they are
the anchor for the player rules), then roster identity, per-player shot counts,
and entry flags.
"""
from __future__ import annotations

import itertools
from collections import Counter
from typing import Any

from ..quarter_breakdown import (
    REGULATION_QUARTER_KEYS,
    coerce_int,
    extract_player_shot_counts,
    extract_team_regulation_quarters,
    normalize_jersey_number,
    player_table_points,
)
from .base import Correction, CorrectionRule

TEAM_KEYS: tuple[str, ...] = ("team_a", "team_b")
_SHOT_FIELDS: tuple[str, ...] = ("one_point", "two_point", "three_point")
# The box-score rule searches subsets of mismatched players (2^n); rosters stay well below this.
_MAX_BOX_SCORE_CANDIDATES = 16

ShotCounts = tuple[int, int, int]


# ---------------------------------------------------------------------------
# Section accessors
# ---------------------------------------------------------------------------

def _team(data: dict[str, Any], team_key: str) -> dict[str, Any]:
    team = data.get(team_key)
    return team if isinstance(team, dict) else {}


def _players(data: dict[str, Any], team_key: str) -> list[Any]:
    players = _team(data, team_key).get("players")
    return players if isinstance(players, list) else []


def _events(data: dict[str, Any], team_key: str) -> list[Any]:
    progressive = data.get("progressive_score")
    events = progressive.get(team_key) if isinstance(progressive, dict) else None
    return events if isinstance(events, list) else []


def _footer(data: dict[str, Any]) -> dict[str, Any]:
    footer = data.get("footer")
    return footer if isinstance(footer, dict) else {}


def _final_score(footer: dict[str, Any], team_key: str) -> int | None:
    final = footer.get("final_score")
    return coerce_int(final.get(team_key)) if isinstance(final, dict) else None


def _extra_points(footer: dict[str, Any], team_key: str) -> int:
    quarters = footer.get("quarters")
    extra = quarters.get("extra") if isinstance(quarters, dict) else None
    value = coerce_int(extra.get(team_key)) if isinstance(extra, dict) else None
    return value if value is not None and value >= 0 else 0


def _player_label(player: dict[str, Any]) -> str:
    number = normalize_jersey_number(player.get("number")) or "?"
    name = player.get("name") or "unknown"
    return f"#{number} ({name})"


# ---------------------------------------------------------------------------
# Evidence helpers
# ---------------------------------------------------------------------------

def _running_scores(events: list[Any]) -> list[int] | None:
    """Return the running scores when every step is a valid 1..3 point increase, else None."""
    scores: list[int] = []
    previous = 0
    for event in events:
        score = coerce_int(event.get("running_score")) if isinstance(event, dict) else None
        if score is None or not 1 <= score - previous <= 3:
            return None
        scores.append(score)
        previous = score
    return scores


def _quarter_boundaries(quarters: list[int]) -> list[int]:
    boundaries: list[int] = []
    cumulative = 0
    for score in quarters:
        cumulative += score
        boundaries.append(cumulative)
    return boundaries


def _boundaries_marked(boundaries: list[int], running_scores: list[int]) -> bool:
    """True when every quarter-end score appears as a running-score mark."""
    marks = set(running_scores)
    return all(boundary == 0 or boundary in marks for boundary in boundaries)


def _players_sum(players: list[Any]) -> int:
    return sum(player_table_points(p) for p in players if isinstance(p, dict))


def _shot_points(counts: ShotCounts) -> int:
    return counts[0] + 2 * counts[1] + 3 * counts[2]


def _progressive_breakdown(events: list[Any]) -> tuple[dict[str, ShotCounts], int]:
    """Shot counts per jersey number from running-score steps, plus points with no number."""
    by_number: dict[str, list[int]] = {}
    unattributed = 0
    previous = 0
    for event in events:
        if not isinstance(event, dict):
            continue
        score = coerce_int(event.get("running_score"))
        if score is None:
            continue
        points = score - previous
        previous = score
        if not 1 <= points <= 3:
            continue
        number = normalize_jersey_number(event.get("player_number"))
        if number is None:
            unattributed += points
            continue
        by_number.setdefault(number, [0, 0, 0])[points - 1] += 1
    return {number: (c[0], c[1], c[2]) for number, c in by_number.items()}, unattributed


def _progressive_matches_footer(data: dict[str, Any], team_key: str) -> bool:
    """True when the progressive score agrees with the footer for one team.

    Requires valid 1..3 steps, quarters that add up to the final score, a last
    mark equal to the final score, and a mark at every quarter-end score.
    """
    footer = _footer(data)
    running = _running_scores(_events(data, team_key))
    quarters = extract_team_regulation_quarters(footer, team_key)
    final = _final_score(footer, team_key)
    if not running or quarters is None or final is None:
        return False
    if sum(quarters) + _extra_points(footer, team_key) != final:
        return False
    return running[-1] == final and _boundaries_marked(_quarter_boundaries(quarters), running)


def _final_score_corroborated(data: dict[str, Any], team_key: str) -> bool:
    """True when at least one other section agrees with the team's final score."""
    footer = _footer(data)
    final = _final_score(footer, team_key)
    if final is None:
        return False
    quarters = extract_team_regulation_quarters(footer, team_key)
    if quarters is not None and sum(quarters) + _extra_points(footer, team_key) == final:
        return True
    running = _running_scores(_events(data, team_key))
    if running and running[-1] == final:
        return True
    return _players_sum(_players(data, team_key)) == final


def _numbers_look_alike(a: str, b: str) -> bool:
    """True when two jersey readings differ by one added, dropped, or changed digit."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    shorter, longer = (a, b) if len(a) < len(b) else (b, a)
    return any(longer[:i] + longer[i + 1:] == shorter for i in range(len(longer)))


def _refers_to_team(text: str, team_key: str, team_name: Any) -> bool:
    aliases = {team_key, team_key[-1]}
    if isinstance(team_name, str) and team_name.strip():
        aliases.add(team_name.strip().lower())
    return text.strip().lower() in aliases


def _unique_minimal_subset(
    candidates: dict[int, tuple[int, ShotCounts]],
    residual: int,
) -> tuple[int, ...] | None:
    """Smallest set of players whose point deltas add up to ``residual``, if it is unique."""
    indices = sorted(candidates)
    for size in range(1, len(indices) + 1):
        hits = [
            combo
            for combo in itertools.combinations(indices, size)
            if sum(candidates[i][0] for i in combo) == residual
        ]
        if len(hits) == 1:
            return hits[0]
        if hits:
            return None
    return None


# ---------------------------------------------------------------------------
# Footer rules
# ---------------------------------------------------------------------------

class FinalScoreConsensusRule(CorrectionRule):
    """Set a final score that is missing or outvoted by the other sections.

    Sources: the final-score reading, the sum of quarters, the last progressive
    mark, and the sum of player points. A value needs at least two sources and
    a strict majority.
    """

    name = "final_score_consensus"
    description = "Fill or fix a team's final score when independent sections agree on another value"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        corrections: list[Correction] = []
        footer = _footer(data)
        final_obj = footer.get("final_score")
        if not isinstance(final_obj, dict):
            return corrections

        for team_key in TEAM_KEYS:
            reading = _final_score(footer, team_key)
            sources: dict[str, int] = {}
            if reading is not None:
                sources["final_score"] = reading
            quarters = extract_team_regulation_quarters(footer, team_key)
            if quarters is not None:
                sources["quarters_sum"] = sum(quarters) + _extra_points(footer, team_key)
            running = _running_scores(_events(data, team_key))
            if running:
                sources["progressive_last"] = running[-1]
            players_sum = _players_sum(_players(data, team_key))
            if players_sum > 0:
                sources["players_sum"] = players_sum

            ranked = Counter(sources.values()).most_common()
            if not ranked:
                continue
            value, support = ranked[0]
            if support < 2 or value == reading or (len(ranked) > 1 and ranked[1][1] == support):
                continue

            original = final_obj.get(team_key)
            final_obj[team_key] = value
            agreeing = sorted(name for name, v in sources.items() if v == value)
            read_note = "" if reading is None else f" (read {reading})"
            corrections.append(
                Correction(
                    rule=self.name,
                    field=f"footer.final_score.{team_key}",
                    original=original,
                    corrected=value,
                    message=(
                        f"Final score for {team_key} set to {value}{read_note}: "
                        f"agreed by {', '.join(agreeing)}."
                    ),
                    evidence={"team": team_key, "sources": sources},
                )
            )
        return corrections


class QuarterFromFinalScoreRule(CorrectionRule):
    """Fill one unreadable regulation quarter as final score minus the other periods.

    The final score must be confirmed by the progressive score (last mark and
    every quarter-end mark) or, without a usable progressive score, by the sum
    of player points.
    """

    name = "quarter_from_final_score"
    description = "Fill one unreadable regulation quarter from the final score and the other quarters"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        corrections: list[Correction] = []
        footer = _footer(data)
        quarters_obj = footer.get("quarters")
        if not isinstance(quarters_obj, dict):
            return corrections

        for team_key in TEAM_KEYS:
            values: dict[str, int | None] = {}
            for key in REGULATION_QUARTER_KEYS:
                quarter = quarters_obj.get(key)
                value = coerce_int(quarter.get(team_key)) if isinstance(quarter, dict) else None
                values[key] = value if value is not None and value >= 0 else None
            missing = [key for key, value in values.items() if value is None]
            final = _final_score(footer, team_key)
            if len(missing) != 1 or final is None or not isinstance(quarters_obj.get(missing[0]), dict):
                continue

            target = missing[0]
            inferred = final - sum(v for v in values.values() if v is not None) - _extra_points(footer, team_key)
            if inferred < 0:
                continue
            filled = [inferred if value is None else value for value in values.values()]

            running = _running_scores(_events(data, team_key))
            if running:
                source = "progressive_score"
                confirmed = running[-1] == final and _boundaries_marked(_quarter_boundaries(filled), running)
            else:
                source = "players_sum"
                confirmed = _players_sum(_players(data, team_key)) == final
            if not confirmed:
                continue

            original = quarters_obj[target].get(team_key)
            quarters_obj[target][team_key] = inferred
            corrections.append(
                Correction(
                    rule=self.name,
                    field=f"footer.quarters.{target}.{team_key}",
                    original=original,
                    corrected=inferred,
                    message=(
                        f"Quarter '{target}' for {team_key} set to {inferred}: final score {final} "
                        f"minus the other periods, confirmed by {source}."
                    ),
                    evidence={
                        "team": team_key,
                        "quarter": target,
                        "final_score": final,
                        "quarters": dict(zip(REGULATION_QUARTER_KEYS, filled)),
                        "extra": _extra_points(footer, team_key),
                        "confirmed_by": source,
                    },
                )
            )
        return corrections


class WinnerFromFinalScoreRule(CorrectionRule):
    """Name the winner when it is missing or names the team with the lower confirmed score."""

    name = "winner_from_final_score"
    description = "Fill or fix the declared winner from confirmed final scores"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        footer = _footer(data)
        score_a = _final_score(footer, "team_a")
        score_b = _final_score(footer, "team_b")
        if score_a is None or score_b is None or score_a == score_b:
            return []
        if not all(_final_score_corroborated(data, team_key) for team_key in TEAM_KEYS):
            return []

        winner_key, loser_key = ("team_a", "team_b") if score_a > score_b else ("team_b", "team_a")
        winner_name = _team(data, winner_key).get("name")
        loser_name = _team(data, loser_key).get("name")
        if not isinstance(winner_name, str) or not winner_name.strip():
            return []

        current = footer.get("winner")
        if isinstance(current, str) and current.strip():
            if _refers_to_team(current, winner_key, winner_name):
                return []
            if not _refers_to_team(current, loser_key, loser_name):
                return []  # unrecognized text (abbreviation, nickname): leave it

        footer["winner"] = winner_name
        return [
            Correction(
                rule=self.name,
                field="footer.winner",
                original=current,
                corrected=winner_name,
                message=f"Winner set to '{winner_name}' ({winner_key}): final score {score_a}-{score_b}.",
                evidence={"team": winner_key, "score_a": score_a, "score_b": score_b},
            )
        ]


# ---------------------------------------------------------------------------
# Player rules
# ---------------------------------------------------------------------------

class RosterNumberFromProgressiveRule(CorrectionRule):
    """Link a progressive-score number missing from the roster to the roster player it belongs to.

    The roster player must have no progressive marks, the same table points as
    the unknown number, and either no readable jersey number or one that differs
    by a single digit. With two or more marks the progressive reading wins and
    the roster number is fixed; with a single mark the roster reading wins and
    that mark is fixed.
    """

    name = "roster_number_from_progressive"
    description = "Reconcile a roster jersey number with the progressive-score number that carries its points"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        corrections: list[Correction] = []
        for team_key in TEAM_KEYS:
            players = _players(data, team_key)
            events = _events(data, team_key)
            if not players or not events:
                continue

            roster = {
                number
                for p in players
                if isinstance(p, dict) and (number := normalize_jersey_number(p.get("number"))) is not None
            }
            marked = {
                number
                for e in events
                if isinstance(e, dict) and (number := normalize_jersey_number(e.get("player_number"))) is not None
            }
            by_number, _ = _progressive_breakdown(events)
            unknown_points = {
                number: _shot_points(counts)
                for number, counts in by_number.items()
                if number not in roster and _shot_points(counts) > 0
            }

            matches: dict[str, list[int]] = {}
            for unknown, points in sorted(unknown_points.items()):
                matches[unknown] = [
                    idx
                    for idx, p in enumerate(players)
                    if isinstance(p, dict)
                    and player_table_points(p) == points
                    and (
                        (number := normalize_jersey_number(p.get("number"))) is None
                        or (number not in marked and _numbers_look_alike(number, unknown))
                    )
                ]
            claimed = Counter(idx for idxs in matches.values() for idx in idxs)

            for unknown, idxs in matches.items():
                if len(idxs) != 1 or claimed[idxs[0]] != 1:
                    continue
                idx = idxs[0]
                player = players[idx]
                roster_number = normalize_jersey_number(player.get("number"))
                event_indices = [
                    i
                    for i, e in enumerate(events)
                    if isinstance(e, dict) and normalize_jersey_number(e.get("player_number")) == unknown
                ]
                evidence = {
                    "team": team_key,
                    "player_index": idx,
                    "roster_number": roster_number,
                    "progressive_number": unknown,
                    "event_indices": event_indices,
                    "points": unknown_points[unknown],
                }

                if roster_number is None or len(event_indices) >= 2:
                    original = player.get("number")
                    label = _player_label(player)
                    player["number"] = unknown
                    corrections.append(
                        Correction(
                            rule=self.name,
                            field=f"{team_key}.players[{idx}].number",
                            original=original,
                            corrected=unknown,
                            message=(
                                f"Jersey number of {team_key} player {label} set to {unknown}: "
                                f"{len(event_indices)} progressive-score mark(s) carry that number and match "
                                f"the player's {unknown_points[unknown]} table points."
                            ),
                            evidence=evidence,
                        )
                    )
                else:
                    event_idx = event_indices[0]
                    event = events[event_idx]
                    original = event.get("player_number")
                    event["player_number"] = roster_number
                    corrections.append(
                        Correction(
                            rule=self.name,
                            field=f"progressive_score.{team_key}[{event_idx}].player_number",
                            original=original,
                            corrected=roster_number,
                            message=(
                                f"Progressive-score mark {event_idx} of {team_key} reassigned from #{unknown} "
                                f"to roster player {_player_label(player)}, whose "
                                f"{unknown_points[unknown]} table points it matches."
                            ),
                            evidence=evidence,
                        )
                    )
        return corrections


class BoxScoreFromProgressiveRule(CorrectionRule):
    """Rebuild per-player 1/2/3-point counts from a progressive score that matches the footer.

    Applies when player points do not add up to the final score. Among the
    players whose table counts disagree with the progressive score, it picks the
    smallest group whose differences explain the gap exactly, and only if that
    group is unique. Covers both misread cells and an empty points table.
    """

    name = "box_score_from_progressive"
    description = "Rebuild per-player 1/2/3-point counts from a progressive score that agrees with the footer"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        corrections: list[Correction] = []
        footer = _footer(data)
        for team_key in TEAM_KEYS:
            players = _players(data, team_key)
            events = _events(data, team_key)
            if not players or not _progressive_matches_footer(data, team_key):
                continue

            by_number, unattributed = _progressive_breakdown(events)
            roster_counts = Counter(
                number
                for p in players
                if isinstance(p, dict) and (number := normalize_jersey_number(p.get("number"))) is not None
            )
            if (
                unattributed
                or any(count > 1 for count in roster_counts.values())
                or any(number not in roster_counts for number in by_number)
            ):
                continue

            final = _final_score(footer, team_key)
            players_sum = _players_sum(players)
            if final is None or players_sum == final:
                continue
            residual = players_sum - final

            candidates: dict[int, tuple[int, ShotCounts]] = {}
            for idx, player in enumerate(players):
                if not isinstance(player, dict):
                    continue
                number = normalize_jersey_number(player.get("number"))
                if number is None:
                    continue
                table = extract_player_shot_counts(player.get("points"))
                progressive = by_number.get(number, (0, 0, 0))
                if table != progressive:
                    candidates[idx] = (_shot_points(table) - _shot_points(progressive), progressive)
            if not candidates or len(candidates) > _MAX_BOX_SCORE_CANDIDATES:
                continue

            chosen = _unique_minimal_subset(candidates, residual)
            if chosen is None:
                continue

            for idx in chosen:
                player = players[idx]
                table = extract_player_shot_counts(player.get("points"))
                original = dict(zip(_SHOT_FIELDS, table))
                corrected = dict(zip(_SHOT_FIELDS, candidates[idx][1]))
                label = _player_label(player)
                player["points"] = corrected
                corrections.append(
                    Correction(
                        rule=self.name,
                        field=f"{team_key}.players[{idx}].points",
                        original=original,
                        corrected=corrected,
                        message=(
                            f"Shot counts of {team_key} player {label} rebuilt from the progressive score: "
                            f"{_shot_points(table)} -> {_shot_points(candidates[idx][1])} points, so player "
                            f"points add up to the final score ({final})."
                        ),
                        evidence={
                            "team": team_key,
                            "player_index": idx,
                            "player_number": normalize_jersey_number(player.get("number")),
                            "players_sum": players_sum,
                            "final_score": final,
                            "residual": residual,
                        },
                    )
                )
        return corrections


class EnteredFromActivityRule(CorrectionRule):
    """Mark a player as entered when the sheet records them scoring or committing a personal foul."""

    name = "entered_from_activity"
    description = "Set entered=True for players with points, progressive marks, or personal fouls"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        corrections: list[Correction] = []
        for team_key in TEAM_KEYS:
            players = _players(data, team_key)
            roster_counts = Counter(
                normalize_jersey_number(p.get("number")) for p in players if isinstance(p, dict)
            )
            marked = Counter(
                normalize_jersey_number(e.get("player_number"))
                for e in _events(data, team_key)
                if isinstance(e, dict)
            )

            for idx, player in enumerate(players):
                if not isinstance(player, dict) or player.get("entered") is True:
                    continue
                reasons: list[str] = []
                if player_table_points(player) > 0:
                    reasons.append("points")
                number = normalize_jersey_number(player.get("number"))
                if number is not None and roster_counts[number] == 1 and marked[number] > 0:
                    reasons.append("progressive_score")
                fouls = player.get("fouls") if isinstance(player.get("fouls"), list) else []
                if any(isinstance(f, str) and f.strip().lower().startswith("p") for f in fouls):
                    reasons.append("personal_fouls")
                if not reasons:
                    continue

                original = player.get("entered")
                player["entered"] = True
                corrections.append(
                    Correction(
                        rule=self.name,
                        field=f"{team_key}.players[{idx}].entered",
                        original=original,
                        corrected=True,
                        message=(
                            f"{team_key} player {_player_label(player)} marked as entered: "
                            f"the sheet records {', '.join(reasons)}."
                        ),
                        evidence={"team": team_key, "player_index": idx, "activity": reasons},
                    )
                )
        return corrections


def default_rules() -> list[CorrectionRule]:
    """Built-in rules in execution order."""
    return [
        FinalScoreConsensusRule(),
        QuarterFromFinalScoreRule(),
        WinnerFromFinalScoreRule(),
        RosterNumberFromProgressiveRule(),
        BoxScoreFromProgressiveRule(),
        EnteredFromActivityRule(),
    ]

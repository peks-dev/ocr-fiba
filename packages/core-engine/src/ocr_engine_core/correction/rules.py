"""
Built-in correction rules — footer totals and player rows.

Each rule writes a value only when other sections that agree with each other
point to exactly one answer. ``default_rules()`` fixes the execution order:
footer totals first (they are the anchor for the player rules), then roster
identity, per-player shot counts, progressive-score repairs, and entry flags.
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
from .evidence import (
    SHOT_FIELDS,
    TEAM_KEYS,
    ShotCounts,
    boundaries_marked,
    extra_points,
    final_score,
    final_score_corroborated,
    footer_section,
    numbers_look_alike,
    player_label,
    progressive_breakdown,
    progressive_matches_footer,
    quarter_boundaries,
    refers_to_team,
    shot_points,
    sum_player_points,
    team_events,
    team_players,
    team_section,
    valid_running_scores,
)

# The box-score rule searches subsets of mismatched players (2^n); rosters stay well below this.
_MAX_BOX_SCORE_CANDIDATES = 16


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
        footer = footer_section(data)
        final_obj = footer.get("final_score")
        if not isinstance(final_obj, dict):
            return corrections

        for team_key in TEAM_KEYS:
            reading = final_score(footer, team_key)
            sources: dict[str, int] = {}
            if reading is not None:
                sources["final_score"] = reading
            quarters = extract_team_regulation_quarters(footer, team_key)
            if quarters is not None:
                sources["quarters_sum"] = sum(quarters) + extra_points(footer, team_key)
            running = valid_running_scores(team_events(data, team_key))
            if running:
                sources["progressive_last"] = running[-1]
            players_sum = sum_player_points(team_players(data, team_key))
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
        footer = footer_section(data)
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
            final = final_score(footer, team_key)
            if len(missing) != 1 or final is None or not isinstance(quarters_obj.get(missing[0]), dict):
                continue

            target = missing[0]
            inferred = final - sum(v for v in values.values() if v is not None) - extra_points(footer, team_key)
            if inferred < 0:
                continue
            filled = [inferred if value is None else value for value in values.values()]

            running = valid_running_scores(team_events(data, team_key))
            if running:
                source = "progressive_score"
                confirmed = running[-1] == final and boundaries_marked(quarter_boundaries(filled), running)
            else:
                source = "players_sum"
                confirmed = sum_player_points(team_players(data, team_key)) == final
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
                        "extra": extra_points(footer, team_key),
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
        footer = footer_section(data)
        score_a = final_score(footer, "team_a")
        score_b = final_score(footer, "team_b")
        if score_a is None or score_b is None or score_a == score_b:
            return []
        if not all(final_score_corroborated(data, team_key) for team_key in TEAM_KEYS):
            return []

        winner_key, loser_key = ("team_a", "team_b") if score_a > score_b else ("team_b", "team_a")
        winner_name = team_section(data, winner_key).get("name")
        loser_name = team_section(data, loser_key).get("name")
        if not isinstance(winner_name, str) or not winner_name.strip():
            return []

        current = footer.get("winner")
        if isinstance(current, str) and current.strip():
            if refers_to_team(current, winner_key, winner_name):
                return []
            if not refers_to_team(current, loser_key, loser_name):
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
            players = team_players(data, team_key)
            events = team_events(data, team_key)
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
            by_number, _ = progressive_breakdown(events)
            unknown_points = {
                number: shot_points(counts)
                for number, counts in by_number.items()
                if number not in roster and shot_points(counts) > 0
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
                        or (number not in marked and numbers_look_alike(number, unknown))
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
                    label = player_label(player)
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
                                f"to roster player {player_label(player)}, whose "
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
        footer = footer_section(data)
        for team_key in TEAM_KEYS:
            players = team_players(data, team_key)
            events = team_events(data, team_key)
            if not players or not progressive_matches_footer(data, team_key):
                continue

            by_number, unattributed = progressive_breakdown(events)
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

            final = final_score(footer, team_key)
            players_sum = sum_player_points(players)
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
                    candidates[idx] = (shot_points(table) - shot_points(progressive), progressive)
            if not candidates or len(candidates) > _MAX_BOX_SCORE_CANDIDATES:
                continue

            chosen = _unique_minimal_subset(candidates, residual)
            if chosen is None:
                continue

            for idx in chosen:
                player = players[idx]
                table = extract_player_shot_counts(player.get("points"))
                original = dict(zip(SHOT_FIELDS, table))
                corrected = dict(zip(SHOT_FIELDS, candidates[idx][1]))
                label = player_label(player)
                player["points"] = corrected
                corrections.append(
                    Correction(
                        rule=self.name,
                        field=f"{team_key}.players[{idx}].points",
                        original=original,
                        corrected=corrected,
                        message=(
                            f"Shot counts of {team_key} player {label} rebuilt from the progressive score: "
                            f"{shot_points(table)} -> {shot_points(candidates[idx][1])} points, so player "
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
            players = team_players(data, team_key)
            roster_counts = Counter(
                normalize_jersey_number(p.get("number")) for p in players if isinstance(p, dict)
            )
            marked = Counter(
                normalize_jersey_number(e.get("player_number"))
                for e in team_events(data, team_key)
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
                            f"{team_key} player {player_label(player)} marked as entered: "
                            f"the sheet records {', '.join(reasons)}."
                        ),
                        evidence={"team": team_key, "player_index": idx, "activity": reasons},
                    )
                )
        return corrections


def default_rules() -> list[CorrectionRule]:
    """Built-in rules in execution order."""
    from .progressive_rules import (
        ProgressiveMissingMarkRule,
        ProgressivePlayerRule,
        ProgressiveRunningScoreRule,
    )

    return [
        FinalScoreConsensusRule(),
        QuarterFromFinalScoreRule(),
        WinnerFromFinalScoreRule(),
        RosterNumberFromProgressiveRule(),
        BoxScoreFromProgressiveRule(),
        ProgressiveRunningScoreRule(),
        ProgressivePlayerRule(),
        ProgressiveMissingMarkRule(),
        EnteredFromActivityRule(),
    ]

"""Quarter-by-quarter scoring breakdown and shared player-number/shot helpers.

Derives per-player quarter scoring from ``progressive_score`` events paired with
``footer.quarters`` boundaries, while keeping ``three_point`` / legacy
``tree_point`` extraction and jersey-number normalization consistent across the
output builder and validation plugins.
"""

from __future__ import annotations

from typing import Any

REGULATION_QUARTER_KEYS: tuple[str, ...] = ("first", "second", "third", "fourth")
QUARTER_KEYS: tuple[str, ...] = ("first", "second", "third", "fourth", "extra")
PERIOD_TO_QUARTER_KEY: dict[int, str] = {
    1: "first",
    2: "second",
    3: "third",
    4: "fourth",
    5: "extra",
}
_POINTS_TO_SHOT_FIELD: dict[int, str] = {
    1: "one_point",
    2: "two_point",
    3: "three_point",
}


def coerce_int(value: Any) -> int | None:
    """Coerce a score-like value to int, tolerating numeric strings and whole floats."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value) if value.is_integer() else None
    if isinstance(value, str):
        text = value.strip()
        if text.lstrip("-").isdigit():
            return int(text)
    return None


def normalize_jersey_number(value: Any) -> str | None:
    """Normalize a player jersey number to a trimmed string, or None when absent."""
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip()
    if not text or text.lower() == "null":
        return None
    return text


def extract_player_shot_counts(points: Any) -> tuple[int, int, int]:
    """Return ``(one_point, two_point, three_point)`` counts, honoring legacy ``tree_point``."""
    if not isinstance(points, dict):
        return 0, 0, 0
    one = coerce_int(points.get("one_point")) or 0
    two = coerce_int(points.get("two_point")) or 0
    raw_three = points.get("three_point")
    if raw_three is None:
        raw_three = points.get("tree_point")
    three = coerce_int(raw_three) or 0
    return one, two, three


def player_table_points(player: dict[str, Any]) -> int:
    """Compute a player's total points from their box-score shot counts."""
    one, two, three = extract_player_shot_counts(player.get("points"))
    return one + (two * 2) + (three * 3)


def extract_team_regulation_quarters(
    footer: dict[str, Any],
    team_key: str,
) -> list[int] | None:
    """Return ``[q1, q2, q3, q4]`` non-negative ints for one team, or None if incomplete."""
    quarters = footer.get("quarters")
    if not isinstance(quarters, dict):
        return None
    scores: list[int] = []
    for quarter_name in REGULATION_QUARTER_KEYS:
        quarter_obj = quarters.get(quarter_name)
        if not isinstance(quarter_obj, dict):
            return None
        value = coerce_int(quarter_obj.get(team_key))
        if value is None or value < 0:
            return None
        scores.append(value)
    return scores


def _empty_quarter_bucket() -> dict[str, int]:
    return {"points": 0, "one_point": 0, "two_point": 0, "three_point": 0}


def _empty_unassigned_by_quarter() -> dict[str, int]:
    return {key: 0 for key in (*QUARTER_KEYS, "unknown_period")}


def _empty_unassigned_reasons() -> dict[str, int]:
    return {
        "null_player": 0,
        "ghost_player": 0,
        "duplicate_jersey": 0,
        "unknown_period": 0,
    }


def _expected_team_total(footer: dict[str, Any], team_key: str, reg_quarters: list[int] | None) -> int | None:
    if reg_quarters is None:
        return None
    quarters = footer.get("quarters")
    extra_obj = quarters.get("extra") if isinstance(quarters, dict) else None
    extra_val = coerce_int(extra_obj.get(team_key)) if isinstance(extra_obj, dict) else None
    extra_pts = extra_val if extra_val is not None and extra_val >= 0 else 0
    return sum(reg_quarters) + extra_pts


def _unavailable_summary(events: list[dict[str, Any]], *, quarters_complete: bool) -> dict[str, Any]:
    unassigned_by_quarter = _empty_unassigned_by_quarter()
    reasons = _empty_unassigned_reasons()
    unassigned_points = 0
    invalid_step_events = 0

    for event in events:
        pts = coerce_int(event.get("points"))
        if pts is None or pts < 1 or pts > 3:
            invalid_step_events += 1
            continue
        period = coerce_int(event.get("period"))
        quarter_key = PERIOD_TO_QUARTER_KEY.get(period) if period is not None else None
        target_key = quarter_key or "unknown_period"
        unassigned_points += pts
        unassigned_by_quarter[target_key] += pts
        reasons["unknown_period"] += pts

    return {
        "status": "unavailable",
        "quarters_complete": quarters_complete,
        "attributed_points": 0,
        "unassigned_points": unassigned_points,
        "unassigned_by_quarter": unassigned_by_quarter,
        "unassigned_points_by_reason": reasons,
        "invalid_step_events": invalid_step_events,
        "quarter_leaders": None,
    }


def _build_quarter_leaders(
    players: list[dict[str, Any]],
    player_buckets: dict[int, dict[str, dict[str, int]]],
) -> dict[str, dict[str, Any]]:
    leaders_by_quarter: dict[str, dict[str, Any]] = {}
    for quarter_key in QUARTER_KEYS:
        scorers = [
            (idx, player_buckets[idx][quarter_key]["points"])
            for idx in sorted(player_buckets)
            if player_buckets[idx][quarter_key]["points"] > 0
        ]
        quarter_attributed = sum(pts for _, pts in scorers)
        max_pts = max((pts for _, pts in scorers), default=0)
        leaders = [
            {
                "player_number": normalize_jersey_number(players[idx].get("number")),
                "name": players[idx].get("name"),
                "points": pts,
            }
            for idx, pts in scorers
            if pts == max_pts
        ]
        leaders_by_quarter[quarter_key] = {
            "attributed_points": quarter_attributed,
            "leaders": leaders,
        }
    return leaders_by_quarter


def annotate_team_quarter_scoring(
    team: dict[str, Any],
    events: list[dict[str, Any]],
    footer: dict[str, Any],
    team_key: str,
) -> dict[str, Any]:
    """Attach ``points_by_quarter`` to each player and ``quarter_scoring_summary`` to ``team``.

    Returns a new team dict without mutating the input players in place.
    """
    raw_players = team.get("players") or []
    players = [dict(p) for p in raw_players if isinstance(p, dict)]

    reg_quarters = extract_team_regulation_quarters(footer, team_key)
    quarters_complete = reg_quarters is not None
    expected_total = _expected_team_total(footer, team_key, reg_quarters)
    progressive_missing = bool(expected_total and expected_total > 0 and len(events) == 0)

    if not quarters_complete or progressive_missing:
        for player in players:
            player["points_by_quarter"] = None
        return {
            **team,
            "players": players,
            "quarter_scoring_summary": _unavailable_summary(
                events,
                quarters_complete=quarters_complete,
            ),
        }

    number_to_indices: dict[str, list[int]] = {}
    for idx, player in enumerate(players):
        num = normalize_jersey_number(player.get("number"))
        if num is not None:
            number_to_indices.setdefault(num, []).append(idx)

    duplicate_numbers = {num for num, idxs in number_to_indices.items() if len(idxs) > 1}
    unique_number_to_idx = {num: idxs[0] for num, idxs in number_to_indices.items() if len(idxs) == 1}

    player_buckets: dict[int, dict[str, dict[str, int]]] = {}
    for idx, player in enumerate(players):
        num = normalize_jersey_number(player.get("number"))
        if num is not None and num not in duplicate_numbers:
            player_buckets[idx] = {key: _empty_quarter_bucket() for key in QUARTER_KEYS}

    unassigned_by_quarter = _empty_unassigned_by_quarter()
    reasons = _empty_unassigned_reasons()
    attributed_by_player: dict[int, int] = {}
    attributed_points = 0
    unassigned_points = 0
    invalid_step_events = 0

    for event in events:
        pts = coerce_int(event.get("points"))
        shot_field = _POINTS_TO_SHOT_FIELD.get(pts) if pts is not None else None
        if shot_field is None:
            invalid_step_events += 1
            continue

        period = coerce_int(event.get("period"))
        quarter_key = PERIOD_TO_QUARTER_KEY.get(period) if period is not None else None
        if quarter_key is None:
            unassigned_points += pts
            unassigned_by_quarter["unknown_period"] += pts
            reasons["unknown_period"] += pts
            continue

        pn = normalize_jersey_number(event.get("player_number"))
        if pn is None:
            unassigned_points += pts
            unassigned_by_quarter[quarter_key] += pts
            reasons["null_player"] += pts
            continue

        if pn in duplicate_numbers:
            unassigned_points += pts
            unassigned_by_quarter[quarter_key] += pts
            reasons["duplicate_jersey"] += pts
            continue

        player_idx = unique_number_to_idx.get(pn)
        if player_idx is None:
            unassigned_points += pts
            unassigned_by_quarter[quarter_key] += pts
            reasons["ghost_player"] += pts
            continue

        bucket = player_buckets[player_idx][quarter_key]
        bucket["points"] += pts
        bucket[shot_field] += 1
        attributed_points += pts
        attributed_by_player[player_idx] = attributed_by_player.get(player_idx, 0) + pts

    all_table_totals_match = True
    for idx, player in enumerate(players):
        if idx in player_buckets:
            player["points_by_quarter"] = player_buckets[idx]
            if player_table_points(player) != attributed_by_player.get(idx, 0):
                all_table_totals_match = False
        else:
            player["points_by_quarter"] = None
            if player_table_points(player) > 0:
                all_table_totals_match = False

    is_complete = (
        unassigned_points == 0
        and invalid_step_events == 0
        and not duplicate_numbers
        and expected_total is not None
        and attributed_points == expected_total
        and all_table_totals_match
    )

    return {
        **team,
        "players": players,
        "quarter_scoring_summary": {
            "status": "complete" if is_complete else "partial",
            "quarters_complete": True,
            "attributed_points": attributed_points,
            "unassigned_points": unassigned_points,
            "unassigned_by_quarter": unassigned_by_quarter,
            "unassigned_points_by_reason": reasons,
            "invalid_step_events": invalid_step_events,
            "quarter_leaders": _build_quarter_leaders(players, player_buckets),
        },
    }

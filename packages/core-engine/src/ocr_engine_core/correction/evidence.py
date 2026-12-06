"""
Evidence helpers shared by correction rules.

Accessors that read sections of a built result defensively, and checks that
decide whether two sections agree (running-score steps, quarter-end marks,
per-player shot counts). None of these functions modify the result.
"""
from __future__ import annotations

from typing import Any

from ..quarter_breakdown import (
    coerce_int,
    extract_team_regulation_quarters,
    normalize_jersey_number,
    player_table_points,
)

TEAM_KEYS: tuple[str, ...] = ("team_a", "team_b")
SHOT_FIELDS: tuple[str, ...] = ("one_point", "two_point", "three_point")

ShotCounts = tuple[int, int, int]


# ---------------------------------------------------------------------------
# Section accessors
# ---------------------------------------------------------------------------

def team_section(data: dict[str, Any], team_key: str) -> dict[str, Any]:
    team = data.get(team_key)
    return team if isinstance(team, dict) else {}


def team_players(data: dict[str, Any], team_key: str) -> list[Any]:
    players = team_section(data, team_key).get("players")
    return players if isinstance(players, list) else []


def team_events(data: dict[str, Any], team_key: str) -> list[Any]:
    progressive = data.get("progressive_score")
    events = progressive.get(team_key) if isinstance(progressive, dict) else None
    return events if isinstance(events, list) else []


def footer_section(data: dict[str, Any]) -> dict[str, Any]:
    footer = data.get("footer")
    return footer if isinstance(footer, dict) else {}


def final_score(footer: dict[str, Any], team_key: str) -> int | None:
    final = footer.get("final_score")
    return coerce_int(final.get(team_key)) if isinstance(final, dict) else None


def extra_points(footer: dict[str, Any], team_key: str) -> int:
    quarters = footer.get("quarters")
    extra = quarters.get("extra") if isinstance(quarters, dict) else None
    value = coerce_int(extra.get(team_key)) if isinstance(extra, dict) else None
    return value if value is not None and value >= 0 else 0


def player_label(player: dict[str, Any]) -> str:
    number = normalize_jersey_number(player.get("number")) or "?"
    name = player.get("name") or "unknown"
    return f"#{number} ({name})"


# ---------------------------------------------------------------------------
# Evidence helpers
# ---------------------------------------------------------------------------

def valid_running_scores(events: list[Any]) -> list[int] | None:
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


def quarter_boundaries(quarters: list[int]) -> list[int]:
    boundaries: list[int] = []
    cumulative = 0
    for score in quarters:
        cumulative += score
        boundaries.append(cumulative)
    return boundaries


def boundaries_marked(boundaries: list[int], running_scores: list[int]) -> bool:
    """True when every quarter-end score appears as a running-score mark."""
    marks = set(running_scores)
    return all(boundary == 0 or boundary in marks for boundary in boundaries)


def sum_player_points(players: list[Any]) -> int:
    return sum(player_table_points(p) for p in players if isinstance(p, dict))


def shot_points(counts: ShotCounts) -> int:
    return counts[0] + 2 * counts[1] + 3 * counts[2]


def progressive_breakdown(events: list[Any]) -> tuple[dict[str, ShotCounts], int]:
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


def progressive_matches_footer(data: dict[str, Any], team_key: str) -> bool:
    """True when the progressive score agrees with the footer for one team.

    Requires valid 1..3 steps, quarters that add up to the final score, a last
    mark equal to the final score, and a mark at every quarter-end score.
    """
    footer = footer_section(data)
    running = valid_running_scores(team_events(data, team_key))
    quarters = extract_team_regulation_quarters(footer, team_key)
    final = final_score(footer, team_key)
    if not running or quarters is None or final is None:
        return False
    if sum(quarters) + extra_points(footer, team_key) != final:
        return False
    return running[-1] == final and boundaries_marked(quarter_boundaries(quarters), running)


def final_score_corroborated(data: dict[str, Any], team_key: str) -> bool:
    """True when at least one other section agrees with the team's final score."""
    footer = footer_section(data)
    final = final_score(footer, team_key)
    if final is None:
        return False
    quarters = extract_team_regulation_quarters(footer, team_key)
    if quarters is not None and sum(quarters) + extra_points(footer, team_key) == final:
        return True
    running = valid_running_scores(team_events(data, team_key))
    if running and running[-1] == final:
        return True
    return sum_player_points(team_players(data, team_key)) == final


def numbers_look_alike(a: str, b: str) -> bool:
    """True when two jersey readings differ by one added, dropped, or changed digit."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    shorter, longer = (a, b) if len(a) < len(b) else (b, a)
    return any(longer[:i] + longer[i + 1:] == shorter for i in range(len(longer)))


def refers_to_team(text: str, team_key: str, team_name: Any) -> bool:
    aliases = {team_key, team_key[-1]}
    if isinstance(team_name, str) and team_name.strip():
        aliases.add(team_name.strip().lower())
    return text.strip().lower() in aliases

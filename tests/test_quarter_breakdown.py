"""Unit tests for Phase 1 per-player quarter scoring breakdown and period isolation."""
from __future__ import annotations

import unittest

from ocr_engine_core.output_builder import build_final_output
from ocr_engine_core.validation import ValidationEngine


def _player(
    name: str,
    number: str | None,
    *,
    one: int = 0,
    two: int = 0,
    three: int = 0,
    use_legacy_key: bool = False,
) -> dict:
    three_key = "tree_point" if use_legacy_key else "three_point"
    return {
        "name": name,
        "number": number,
        "points": {"one_point": one, "two_point": two, three_key: three},
        "fouls": [],
        "entered": True,
        "started": True,
    }


def _quarters(
    a: tuple[int | str | None, int | str | None, int | str | None, int | str | None],
    b: tuple[int | str | None, int | str | None, int | str | None, int | str | None],
    extra: tuple[int | None, int | None] = (None, None),
) -> dict:
    return {
        "first": {"team_a": a[0], "team_b": b[0]},
        "second": {"team_a": a[1], "team_b": b[1]},
        "third": {"team_a": a[2], "team_b": b[2]},
        "fourth": {"team_a": a[3], "team_b": b[3]},
        "extra": {"team_a": extra[0], "team_b": extra[1]},
    }


class QuarterBreakdownTest(unittest.TestCase):
    def test_complete_game_with_leading_zero_jerseys_and_overtime(self) -> None:
        raw = {
            "team_a": {
                "name": "Panteras",
                "players": [
                    _player("Alfonso", "4", one=1, two=1, three=1),   # 6 pts
                    _player("Eduardo", "04", one=0, two=2, three=0),  # 4 pts
                    _player("Banca", None, one=0, two=0, three=0),    # 0 pts, no number
                ],
            },
            "team_b": {
                "name": "Mambas",
                "players": [
                    _player("Carlos", "10", one=1, two=2, three=0),   # 5 pts
                ],
            },
            "progressive_score": {
                "team_a": [
                    {"player_number": "4", "running_score": 2},   # Q1: 2p (#4)
                    {"player_number": "04", "running_score": 4},  # Q1: 2p (#04)
                    {"player_number": "4", "running_score": 7},   # Q2: 3p (#4)
                    {"player_number": "04", "running_score": 9},  # Q4: 2p (#04)
                    {"player_number": "4", "running_score": 10},  # OT: 1p (#4)
                ],
                "team_b": [
                    {"player_number": "10", "running_score": 2},
                    {"player_number": "10", "running_score": 4},
                    {"player_number": "10", "running_score": 5},
                ],
            },
            "footer": {
                "final_score": {"team_a": 10, "team_b": 5},
                "winner": "panteras",
                "quarters": _quarters((4, 3, 0, 2), (2, 2, 1, 0), extra=(1, None)),
            },
        }

        out = build_final_output(raw, processing_time_ms=10, model="test")
        players_a = out["team_a"]["players"]

        self.assertEqual(
            players_a[0]["points_by_quarter"],
            {
                "first": {"points": 2, "one_point": 0, "two_point": 1, "three_point": 0},
                "second": {"points": 3, "one_point": 0, "two_point": 0, "three_point": 1},
                "third": {"points": 0, "one_point": 0, "two_point": 0, "three_point": 0},
                "fourth": {"points": 0, "one_point": 0, "two_point": 0, "three_point": 0},
                "extra": {"points": 1, "one_point": 1, "two_point": 0, "three_point": 0},
            },
        )
        self.assertEqual(
            players_a[1]["points_by_quarter"],
            {
                "first": {"points": 2, "one_point": 0, "two_point": 1, "three_point": 0},
                "second": {"points": 0, "one_point": 0, "two_point": 0, "three_point": 0},
                "third": {"points": 0, "one_point": 0, "two_point": 0, "three_point": 0},
                "fourth": {"points": 2, "one_point": 0, "two_point": 1, "three_point": 0},
                "extra": {"points": 0, "one_point": 0, "two_point": 0, "three_point": 0},
            },
        )
        # Bench player without a jersey number does not get misleading zeros.
        self.assertIsNone(players_a[2]["points_by_quarter"])

        summary_a = out["team_a"]["quarter_scoring_summary"]
        self.assertEqual(summary_a["status"], "complete")
        self.assertTrue(summary_a["quarters_complete"])
        self.assertEqual(summary_a["attributed_points"], 10)
        self.assertEqual(summary_a["unassigned_points"], 0)
        # Q1 tie between #4 and #04 at 2 pts each.
        self.assertEqual(
            [leader["player_number"] for leader in summary_a["quarter_leaders"]["first"]["leaders"]],
            ["4", "04"],
        )
        self.assertEqual(summary_a["quarter_leaders"]["third"]["leaders"], [])
        self.assertEqual(
            summary_a["quarter_leaders"]["extra"]["leaders"],
            [{"player_number": "4", "name": "alfonso", "points": 1}],
        )

    def test_incomplete_footer_on_one_team_only_blocks_that_team(self) -> None:
        raw = {
            "team_a": {"name": "Alpha", "players": [_player("Uno", "5", two=2)]},
            "team_b": {"name": "Beta", "players": [_player("Dos", "8", two=2)]},
            "progressive_score": {
                "team_a": [
                    {"player_number": "5", "running_score": 2},
                    {"player_number": "5", "running_score": 4},
                ],
                "team_b": [
                    {"player_number": "8", "running_score": 2},
                    {"player_number": "8", "running_score": 4},
                ],
            },
            "footer": {
                "final_score": {"team_a": 4, "team_b": 4},
                "quarters": _quarters((2, "n/a", 0, 0), (2, 2, 0, 0)),
            },
        }

        out = build_final_output(raw, processing_time_ms=10, model="test")

        # team_a lacks complete footer quarters -> periods unassigned & breakdown unavailable.
        self.assertIsNone(out["progressive_score"]["team_a"][0].get("period"))
        self.assertIsNone(out["team_a"]["players"][0]["points_by_quarter"])
        summary_a = out["team_a"]["quarter_scoring_summary"]
        self.assertEqual(summary_a["status"], "unavailable")
        self.assertFalse(summary_a["quarters_complete"])
        self.assertEqual(summary_a["unassigned_points"], 4)
        self.assertEqual(summary_a["unassigned_points_by_reason"]["unknown_period"], 4)
        self.assertIsNone(summary_a["quarter_leaders"])

        # team_b has complete footer quarters -> still reassigned and attributed independently.
        self.assertEqual([e.get("period") for e in out["progressive_score"]["team_b"]], [1, 2])
        self.assertEqual(out["team_b"]["quarter_scoring_summary"]["status"], "complete")
        self.assertEqual(out["team_b"]["players"][0]["points_by_quarter"]["first"]["points"], 2)
        self.assertEqual(out["team_b"]["players"][0]["points_by_quarter"]["second"]["points"], 2)

    def test_missing_progressive_when_footer_nonzero_marks_unavailable(self) -> None:
        raw = {
            "team_a": {"name": "Alpha", "players": [_player("Uno", "5", two=5)]},
            "team_b": {"name": "Beta", "players": []},
            "progressive_score": {"team_a": [], "team_b": []},
            "footer": {
                "final_score": {"team_a": 10, "team_b": 0},
                "quarters": _quarters((4, 6, 0, 0), (0, 0, 0, 0)),
            },
        }

        out = build_final_output(raw, processing_time_ms=10, model="test")
        self.assertIsNone(out["team_a"]["players"][0]["points_by_quarter"])
        self.assertEqual(out["team_a"]["quarter_scoring_summary"]["status"], "unavailable")
        self.assertTrue(out["team_a"]["quarter_scoring_summary"]["quarters_complete"])

    def test_null_player_ghost_player_and_invalid_step_tracked_as_partial(self) -> None:
        raw = {
            "team_a": {
                "name": "Alpha",
                "players": [_player("Uno", "5", two=2)],
            },
            "team_b": {"name": "Beta", "players": []},
            "progressive_score": {
                "team_a": [
                    {"player_number": "5", "running_score": 2},    # Q1: 2p attributed
                    {"player_number": None, "running_score": 4},   # Q1: 2p null_player
                    {"player_number": "99", "running_score": 7},   # Q2: 3p ghost_player
                    {"player_number": "5", "running_score": 11},   # Q3: diff=4 -> invalid_step
                ],
                "team_b": [],
            },
            "footer": {
                "final_score": {"team_a": 11, "team_b": 0},
                "quarters": _quarters((4, 3, 4, 0), (0, 0, 0, 0)),
            },
        }

        out = build_final_output(raw, processing_time_ms=10, model="test")
        summary = out["team_a"]["quarter_scoring_summary"]
        self.assertEqual(summary["status"], "partial")
        self.assertEqual(summary["attributed_points"], 2)
        self.assertEqual(summary["unassigned_points"], 5)
        self.assertEqual(summary["unassigned_by_quarter"]["first"], 2)
        self.assertEqual(summary["unassigned_by_quarter"]["second"], 3)
        self.assertEqual(summary["unassigned_points_by_reason"]["null_player"], 2)
        self.assertEqual(summary["unassigned_points_by_reason"]["ghost_player"], 3)
        self.assertEqual(summary["invalid_step_events"], 1)
        self.assertEqual(out["team_a"]["players"][0]["points_by_quarter"]["first"]["points"], 2)

    def test_duplicate_jersey_numbers_are_not_guessed(self) -> None:
        raw = {
            "team_a": {
                "name": "Alpha",
                "players": [
                    _player("Primero", "7", two=1),
                    _player("Segundo", "7", two=1),
                ],
            },
            "team_b": {"name": "Beta", "players": []},
            "progressive_score": {
                "team_a": [
                    {"player_number": "7", "running_score": 2},
                    {"player_number": "7", "running_score": 4},
                ],
                "team_b": [],
            },
            "footer": {
                "final_score": {"team_a": 4, "team_b": 0},
                "quarters": _quarters((4, 0, 0, 0), (0, 0, 0, 0)),
            },
        }

        out = build_final_output(raw, processing_time_ms=10, model="test")
        for player in out["team_a"]["players"]:
            self.assertIsNone(player["points_by_quarter"])
        summary = out["team_a"]["quarter_scoring_summary"]
        self.assertEqual(summary["status"], "partial")
        self.assertEqual(summary["attributed_points"], 0)
        self.assertEqual(summary["unassigned_points"], 4)
        self.assertEqual(summary["unassigned_points_by_reason"]["duplicate_jersey"], 4)

    def test_legacy_tree_point_compatible_with_validation_plugins(self) -> None:
        raw = {
            "team_a": {
                "name": "Alpha",
                "players": [_player("Uno", "4", one=1, two=1, three=1, use_legacy_key=True)],
            },
            "team_b": {"name": "Beta", "players": []},
            "progressive_score": {
                "team_a": [
                    {"player_number": "4", "running_score": 1},
                    {"player_number": "4", "running_score": 3},
                    {"player_number": "4", "running_score": 6},
                ],
                "team_b": [],
            },
            "footer": {
                "final_score": {"team_a": 6, "team_b": 0},
                "winner": "alpha",
                "quarters": _quarters((3, 3, 0, 0), (0, 0, 0, 0)),
            },
        }
        built = build_final_output(raw, processing_time_ms=10, model="test")
        self.assertEqual(built["team_a"]["players"][0]["points"], {"one_point": 1, "two_point": 1, "three_point": 1})
        validated = ValidationEngine().validate(built)
        self.assertEqual(validated["match_status"], "success")
        self.assertEqual(validated["validation_warnings"], [])


if __name__ == "__main__":
    unittest.main()

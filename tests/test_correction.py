"""Unit tests for the cross-section correction phase (correction/ + core_applied_corrections)."""
from __future__ import annotations

import copy
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from ocr_engine_core.config.pipeline_config import PipelineConfig
from ocr_engine_core.correction import (
    CellQuery,
    CellReading,
    CellReadResult,
    Correction,
    CorrectionEngine,
    CorrectionRule,
    default_rules,
    parse_cell_readings,
)
from ocr_engine_core.extractor import PROGRESSIVE_CELLS_MAX_TOKENS, Extractor
from ocr_engine_core.providers import FallbackCallResult
from ocr_engine_core.providers.base import ModelProvider, TokenUsage
from ocr_engine_core.resources.schemas import load_schema
from ocr_engine_core.toolbox import OcrToolbox
from ocr_engine_core.output_builder import build_final_output
from ocr_engine_core.validation import ValidationEngine


def _player(name: str, number: str | None, *, one: int = 0, two: int = 0, three: int = 0,
            entered: bool = True, fouls: list[str] | None = None) -> dict[str, Any]:
    return {
        "name": name,
        "number": number,
        "points": {"one_point": one, "two_point": two, "three_point": three},
        "fouls": list(fouls or []),
        "entered": entered,
        "started": False,
    }


def _quarters(a: tuple, b: tuple, extra: tuple = (None, None)) -> dict[str, Any]:
    keys = ("first", "second", "third", "fourth")
    quarters = {key: {"team_a": a[i], "team_b": b[i]} for i, key in enumerate(keys)}
    quarters["extra"] = {"team_a": extra[0], "team_b": extra[1]}
    return quarters


def _raw_game() -> dict[str, Any]:
    """A fully consistent game: Panteras 16 - Mambas 5."""
    return {
        "team_a": {
            "name": "Panteras",
            "players": [
                _player("Ana", "4", one=1, two=2, three=1),   # 8 pts
                _player("Bea", "7", two=3),                   # 6 pts
                _player("Cris", "10", one=2),                 # 2 pts
                _player("Dani", "12", entered=False),         # bench
            ],
        },
        "team_b": {
            "name": "Mambas",
            "players": [
                _player("Eva", "5", two=2),                   # 4 pts
                _player("Flor", "8", one=1),                  # 1 pt
            ],
        },
        "progressive_score": {
            "team_a": [
                {"player_number": "4", "running_score": 2},
                {"player_number": "7", "running_score": 4},
                {"player_number": "10", "running_score": 5},   # end Q1 (5)
                {"player_number": "4", "running_score": 8},
                {"player_number": "7", "running_score": 10},   # end Q2 (10)
                {"player_number": "4", "running_score": 12},
                {"player_number": "10", "running_score": 13},  # end Q3 (13)
                {"player_number": "7", "running_score": 15},
                {"player_number": "4", "running_score": 16},   # end Q4 (16)
            ],
            "team_b": [
                {"player_number": "5", "running_score": 2},
                {"player_number": "8", "running_score": 3},    # end Q1 (3)
                {"player_number": "5", "running_score": 5},    # end Q2 (5)
            ],
        },
        "footer": {
            "final_score": {"team_a": 16, "team_b": 5},
            "winner": "Panteras",
            "quarters": _quarters((5, 5, 3, 3), (3, 2, 0, 0)),
        },
    }


def _missing_free_throw_game() -> dict[str, Any]:
    """Mambas' progressive misses one free throw that fits in two positions."""
    raw = _raw_game()
    raw["team_b"]["players"] = [
        _player("Eva", "5", two=1, three=1),  # 5 pts
        _player("Flor", "8", one=2),          # 2 pts
    ]
    # Real marks: #8 1, #5 4, #8 5, #5 7. Flor's free throw at 5 was not read,
    # so Eva's last basket reads as a triple and either Eva triple could hide it.
    raw["progressive_score"]["team_b"] = [
        {"player_number": "8", "running_score": 1},
        {"player_number": "5", "running_score": 4},
        {"player_number": "5", "running_score": 7},
    ]
    raw["footer"]["final_score"]["team_b"] = 7
    raw["footer"]["quarters"] = _quarters((5, 5, 3, 3), (4, 3, 0, 0))
    return raw


def _misread_running_score_game() -> dict[str, Any]:
    """Panteras' mark at 15 reads 51 and Bea's box score is misread, so only a re-read can tell 14 from 15."""
    raw = _raw_game()
    raw["progressive_score"]["team_a"][7]["running_score"] = 51
    raw["team_a"]["players"][1]["points"]["two_point"] = 5  # box score cannot decide 14 vs 15
    return raw


def _built(raw: dict[str, Any]) -> dict[str, Any]:
    return build_final_output(raw, processing_time_ms=10, model="test")


def _run(raw: dict[str, Any], mode: str = "apply") -> tuple[dict[str, Any], list[Correction]]:
    outcome = CorrectionEngine(mode=mode).correct(_built(raw))
    validated = ValidationEngine().validate(outcome.result)
    return validated, outcome.corrections


def _warning_types(result: dict[str, Any]) -> list[str]:
    return [w["type"] for w in result["validation_warnings"]]


class BaselineTest(unittest.TestCase):
    def test_consistent_game_needs_no_correction(self) -> None:
        result, corrections = _run(_raw_game())
        self.assertEqual(corrections, [])
        self.assertEqual(result["corrections"], [])
        self.assertEqual(result["match_status"], "success")
        self.assertEqual(result["meta"]["correction_mode"], "apply")

    def test_build_final_output_always_includes_empty_corrections(self) -> None:
        self.assertEqual(_built(_raw_game())["corrections"], [])


class BoxScoreFromProgressiveTest(unittest.TestCase):
    def test_misread_cell_is_rebuilt_and_sheet_ends_success(self) -> None:
        raw = _raw_game()
        raw["team_a"]["players"][1]["points"]["two_point"] = 5  # Bea: 10 pts instead of 6

        result, corrections = _run(raw)

        self.assertEqual([c.rule for c in corrections], ["box_score_from_progressive"])
        record = result["corrections"][0]
        self.assertTrue(record["applied"])
        self.assertEqual(record["field"], "team_a.players[1].points")
        self.assertEqual(record["original"], {"one_point": 0, "two_point": 5, "three_point": 0})
        self.assertEqual(record["corrected"], {"one_point": 0, "two_point": 3, "three_point": 0})
        self.assertEqual(result["team_a"]["players"][1]["points"]["two_point"], 3)
        self.assertEqual(result["team_a"]["quarter_scoring_summary"]["status"], "complete")
        self.assertEqual(_warning_types(result), ["auto_correction"])
        self.assertEqual(result["validation_warnings"][0]["severity"], "low")
        self.assertEqual(result["match_status"], "success")
        self.assertEqual(result["confidence"]["level"], "high")

    def test_empty_points_table_is_filled_from_progressive(self) -> None:
        raw = _raw_game()
        for player in raw["team_a"]["players"]:
            player["points"] = {"one_point": 0, "two_point": 0, "three_point": 0}

        result, corrections = _run(raw)

        self.assertEqual(len(corrections), 3)
        points = [p["points"] for p in result["team_a"]["players"]]
        self.assertEqual(points[0], {"one_point": 1, "two_point": 2, "three_point": 1})
        self.assertEqual(points[1], {"one_point": 0, "two_point": 3, "three_point": 0})
        self.assertEqual(points[2], {"one_point": 2, "two_point": 0, "three_point": 0})
        self.assertEqual(points[3], {"one_point": 0, "two_point": 0, "three_point": 0})
        self.assertEqual(result["match_status"], "success")

    def test_only_the_player_that_explains_the_gap_is_corrected(self) -> None:
        raw = _raw_game()
        raw["team_a"]["players"][1]["points"]["two_point"] = 5     # Bea +4 in table
        raw["progressive_score"]["team_a"][2]["player_number"] = "4"  # Cris' free throw read as #4

        result, corrections = _run(raw)

        self.assertEqual([c.field for c in corrections if c.applied], ["team_a.players[1].points"])
        # Ana's two free throws are the candidates for Cris' missing one: listed, not applied.
        suggestions = [c for c in corrections if not c.applied]
        self.assertEqual({c.rule for c in suggestions}, {"progressive_player_from_box_score"})
        self.assertEqual(
            [(c.field, c.corrected, c.confidence) for c in suggestions],
            [
                ("progressive_score.team_a[2].player_number", "10", "low"),
                ("progressive_score.team_a[8].player_number", "10", "low"),
            ],
        )
        self.assertEqual(result["progressive_score"]["team_a"][2]["player_number"], "4")
        self.assertEqual(result["team_a"]["players"][0]["points"]["one_point"], 1)  # Ana untouched
        self.assertEqual(result["team_a"]["players"][2]["points"]["one_point"], 2)  # Cris untouched
        self.assertEqual(_warning_types(result).count("player_progressive_mismatch"), 2)
        self.assertEqual(result["match_status"], "needs_review")

    def test_ambiguous_gap_is_left_alone(self) -> None:
        raw = _raw_game()
        raw["team_a"]["players"][0]["points"]["two_point"] = 3  # Ana +2
        raw["team_a"]["players"][2]["points"]["two_point"] = 1  # Cris +2
        raw["team_a"]["players"][1]["points"]["two_point"] = 2  # Bea -2 -> gap +2 has two answers

        result, corrections = _run(raw)

        self.assertEqual(corrections, [])
        self.assertIn("player_points_mismatch", _warning_types(result))

    def test_progressive_that_misses_the_final_score_is_not_trusted(self) -> None:
        raw = _raw_game()
        raw["team_a"]["players"][1]["points"]["two_point"] = 5
        raw["progressive_score"]["team_a"].pop()  # last mark 15, final 16

        _, corrections = _run(raw)

        self.assertEqual(corrections, [])

    def test_unattributed_progressive_points_block_the_rule(self) -> None:
        raw = _raw_game()
        raw["team_a"]["players"][1]["points"]["two_point"] = 5
        raw["progressive_score"]["team_a"][1]["player_number"] = None

        _, corrections = _run(raw)

        self.assertEqual(corrections, [])


class RosterNumberFromProgressiveTest(unittest.TestCase):
    def test_roster_number_follows_repeated_progressive_reading(self) -> None:
        raw = _raw_game()
        raw["team_a"]["players"][1]["number"] = "70"  # Bea's 7 read as 70; three marks say 7

        result, corrections = _run(raw)

        self.assertEqual([c.rule for c in corrections], ["roster_number_from_progressive"])
        self.assertEqual(corrections[0].field, "team_a.players[1].number")
        self.assertEqual((corrections[0].original, corrections[0].corrected), ("70", "7"))
        self.assertEqual(result["team_a"]["players"][1]["number"], "7")
        self.assertIsNotNone(result["team_a"]["players"][1]["points_by_quarter"])
        self.assertEqual(result["match_status"], "success")

    def test_single_mark_is_reassigned_to_roster_player(self) -> None:
        raw = _raw_game()
        raw["progressive_score"]["team_b"][1]["player_number"] = "3"  # Flor's #8 read as 3

        result, corrections = _run(raw)

        self.assertEqual(corrections[0].field, "progressive_score.team_b[1].player_number")
        self.assertEqual((corrections[0].original, corrections[0].corrected), ("3", "8"))
        self.assertEqual(result["team_b"]["players"][1]["number"], "8")
        self.assertEqual(result["progressive_score"]["team_b"][1]["player_number"], "8")
        self.assertEqual(result["match_status"], "success")

    def test_unreadable_roster_number_is_filled(self) -> None:
        raw = _raw_game()
        raw["team_b"]["players"][1]["number"] = None

        result, corrections = _run(raw)

        self.assertEqual(corrections[0].field, "team_b.players[1].number")
        self.assertEqual(result["team_b"]["players"][1]["number"], "8")

    def test_two_possible_owners_leave_the_number_alone(self) -> None:
        raw = _raw_game()
        raw["progressive_score"]["team_b"][1]["player_number"] = "3"
        raw["team_b"]["players"].append(_player("Gina", "9", one=1))  # also 1 pt, no marks

        _, corrections = _run(raw)

        self.assertNotIn("roster_number_from_progressive", [c.rule for c in corrections])


class EnteredFromActivityTest(unittest.TestCase):
    def test_scoring_player_is_marked_entered(self) -> None:
        raw = _raw_game()
        raw["team_a"]["players"][2]["entered"] = False

        result, corrections = _run(raw)

        self.assertEqual([c.field for c in corrections], ["team_a.players[2].entered"])
        self.assertEqual(corrections[0].evidence["activity"], ["points", "progressive_score"])
        self.assertTrue(result["team_a"]["players"][2]["entered"])
        self.assertFalse(result["team_a"]["players"][3]["entered"])  # bench player untouched

    def test_personal_foul_counts_but_disqualifying_foul_does_not(self) -> None:
        raw = _raw_game()
        raw["team_a"]["players"][3]["fouls"] = ["d"]
        _, corrections = _run(raw)
        self.assertEqual(corrections, [])

        raw["team_a"]["players"][3]["fouls"] = ["p1"]
        result, corrections = _run(raw)
        self.assertEqual(corrections[0].evidence["activity"], ["personal_fouls"])
        self.assertTrue(result["team_a"]["players"][3]["entered"])


class FooterRulesTest(unittest.TestCase):
    def test_missing_final_score_is_filled_by_consensus(self) -> None:
        raw = _raw_game()
        raw["footer"]["final_score"]["team_a"] = None

        result, corrections = _run(raw)

        self.assertEqual([c.rule for c in corrections], ["final_score_consensus"])
        self.assertEqual(result["footer"]["final_score"]["team_a"], 16)
        self.assertEqual(
            corrections[0].evidence["sources"],
            {"quarters_sum": 16, "progressive_last": 16, "players_sum": 16},
        )
        self.assertEqual(result["match_status"], "success")

    def test_outvoted_final_score_is_fixed(self) -> None:
        raw = _raw_game()
        raw["footer"]["final_score"]["team_a"] = 61

        result, _ = _run(raw)

        self.assertEqual(result["footer"]["final_score"]["team_a"], 16)

    def test_tied_vote_leaves_final_score_alone(self) -> None:
        raw = _raw_game()
        raw["footer"]["final_score"]["team_a"] = 20
        raw["team_a"]["players"][1]["points"]["two_point"] = 5  # players sum 20 = final reading

        result, corrections = _run(raw)

        self.assertEqual(corrections, [])
        self.assertEqual(result["footer"]["final_score"]["team_a"], 20)

    def test_missing_quarter_is_filled_when_progressive_marks_every_boundary(self) -> None:
        raw = _raw_game()
        raw["footer"]["quarters"]["third"]["team_a"] = None

        result, corrections = _run(raw)

        self.assertEqual([c.field for c in corrections], ["footer.quarters.third.team_a"])
        self.assertEqual(result["footer"]["quarters"]["third"]["team_a"], 3)
        periods = [e["period"] for e in result["progressive_score"]["team_a"]]
        self.assertEqual(periods, [1, 1, 1, 2, 2, 3, 3, 4, 4])
        self.assertEqual(result["team_a"]["quarter_scoring_summary"]["status"], "complete")
        self.assertEqual(result["match_status"], "success")

    def test_missing_quarter_is_not_filled_without_a_boundary_mark(self) -> None:
        raw = _raw_game()
        raw["footer"]["quarters"]["third"]["team_a"] = None
        del raw["progressive_score"]["team_a"][6]  # no mark at 13 (end of Q3)
        raw["team_a"]["players"][2]["points"]["one_point"] = 1

        _, corrections = _run(raw)

        self.assertNotIn("quarter_from_final_score", [c.rule for c in corrections])

    def test_missing_or_losing_winner_is_set_to_the_higher_score(self) -> None:
        for reading in (None, "Mambas", "team_b"):
            with self.subTest(reading=reading):
                raw = _raw_game()
                raw["footer"]["winner"] = reading
                result, corrections = _run(raw)
                self.assertEqual([c.rule for c in corrections], ["winner_from_final_score"])
                self.assertEqual(result["footer"]["winner"], "panteras")
                self.assertEqual(result["match_status"], "success")

    def test_unrecognized_winner_text_and_ties_are_left_alone(self) -> None:
        raw = _raw_game()
        raw["footer"]["winner"] = "pant."
        _, corrections = _run(raw)
        self.assertEqual(corrections, [])

        tied = _raw_game()
        tied["footer"]["winner"] = None
        tied["footer"]["final_score"]["team_b"] = 16
        tied["footer"]["quarters"]["third"]["team_b"] = 11
        result, corrections = _run(tied)
        self.assertNotIn("winner_from_final_score", [c.rule for c in corrections])
        self.assertIsNone(result["footer"]["winner"])


def _applied(corrections: list[Correction]) -> list[Correction]:
    return [c for c in corrections if c.applied]


def _suggested(corrections: list[Correction]) -> list[Correction]:
    return [c for c in corrections if not c.applied]


class ProgressiveRunningScoreTest(unittest.TestCase):
    def test_misread_mark_fixed_when_box_score_confirms_the_only_fit(self) -> None:
        cases = {
            "quarter_end": (4, 16, 10),  # 8 -> 16 -> 12 breaks two steps; 10 is the Q2 end mark
            "last_mark": (8, 61, 16),    # last mark must equal the final score
            "mid_quarter": (7, 51, 15),  # 14 or 15 fit the steps; only 15 matches Bea's box score
        }
        for label, (index, misread, expected) in cases.items():
            with self.subTest(label):
                raw = _raw_game()
                raw["progressive_score"]["team_a"][index]["running_score"] = misread

                result, corrections = _run(raw)

                self.assertEqual([c.rule for c in _applied(corrections)], ["progressive_running_score_from_neighbors"])
                self.assertEqual(corrections[0].field, f"progressive_score.team_a[{index}].running_score")
                self.assertEqual((corrections[0].original, corrections[0].corrected), (misread, expected))
                self.assertEqual(corrections[0].confidence, "high")
                self.assertEqual(result["progressive_score"]["team_a"][index]["running_score"], expected)
                self.assertEqual(result["team_a"]["quarter_scoring_summary"]["status"], "complete")
                self.assertEqual(result["match_status"], "success")

    def test_unconfirmed_single_fit_is_only_suggested(self) -> None:
        raw = _raw_game()
        raw["progressive_score"]["team_a"][4]["running_score"] = 16
        raw["team_a"]["players"][1]["points"]["two_point"] = 5  # box score no longer adds up

        result, corrections = _run(raw)

        progressive = [c for c in corrections if c.rule == "progressive_running_score_from_neighbors"]
        self.assertEqual([(c.corrected, c.confidence, c.applied) for c in progressive], [(10, "medium", False)])
        self.assertEqual(result["progressive_score"]["team_a"][4]["running_score"], 16)
        self.assertNotIn("auto_correction", _warning_types(result))
        self.assertEqual(result["match_status"], "needs_review")

    def test_several_fits_without_box_score_are_low_alternatives(self) -> None:
        raw = _raw_game()
        raw["progressive_score"]["team_a"][7]["running_score"] = 51
        raw["team_a"]["players"][1]["points"]["two_point"] = 5

        result, corrections = _run(raw)

        progressive = [c for c in corrections if c.rule == "progressive_running_score_from_neighbors"]
        self.assertEqual([(c.corrected, c.confidence) for c in progressive], [(14, "low"), (15, "low")])
        self.assertEqual([c.evidence["option"] for c in progressive], [1, 2])
        self.assertEqual(result["progressive_score"]["team_a"][7]["running_score"], 51)


class ProgressivePlayerTest(unittest.TestCase):
    def test_unreadable_number_goes_to_the_only_player_missing_that_shot(self) -> None:
        raw = _raw_game()
        raw["progressive_score"]["team_a"][1]["player_number"] = None  # Bea's first 2-pointer

        result, corrections = _run(raw)

        self.assertEqual([c.rule for c in _applied(corrections)], ["progressive_player_from_box_score"])
        self.assertEqual(corrections[0].field, "progressive_score.team_a[1].player_number")
        self.assertEqual((corrections[0].original, corrections[0].corrected), (None, "7"))
        self.assertEqual(result["progressive_score"]["team_a"][1]["player_number"], "7")
        self.assertEqual(result["match_status"], "success")

    def test_mark_credited_to_a_player_without_that_shot_is_moved(self) -> None:
        raw = _raw_game()
        raw["progressive_score"]["team_a"][2]["player_number"] = "7"  # Cris' free throw read as Bea's

        result, corrections = _run(raw)

        self.assertEqual([(c.field, c.original, c.corrected) for c in _applied(corrections)],
                         [("progressive_score.team_a[2].player_number", "7", "10")])
        self.assertEqual(result["match_status"], "success")

    def test_two_players_missing_the_same_shot_give_low_alternatives(self) -> None:
        raw = _raw_game()
        raw["progressive_score"]["team_a"][2]["player_number"] = None  # Cris' free throw
        raw["progressive_score"]["team_a"][8]["player_number"] = None  # Ana's free throw

        result, corrections = _run(raw)

        self.assertEqual(_applied(corrections), [])
        self.assertEqual(
            [(c.field, c.corrected, c.confidence) for c in corrections],
            [
                ("progressive_score.team_a[2].player_number", "4", "low"),
                ("progressive_score.team_a[2].player_number", "10", "low"),
                ("progressive_score.team_a[8].player_number", "4", "low"),
                ("progressive_score.team_a[8].player_number", "10", "low"),
            ],
        )
        self.assertIsNone(result["progressive_score"]["team_a"][2]["player_number"])


class ProgressiveMissingMarkTest(unittest.TestCase):
    def test_single_fitting_insertion_is_a_medium_suggestion(self) -> None:
        raw = _raw_game()
        del raw["progressive_score"]["team_a"][6]  # Cris' free throw at 13: Bea's 15 now reads as a triple

        result, corrections = _run(raw)

        self.assertEqual(len(corrections), 1)
        suggestion = corrections[0]
        self.assertEqual(suggestion.rule, "progressive_missing_mark_from_box_score")
        self.assertEqual((suggestion.field, suggestion.confidence, suggestion.applied),
                         ("progressive_score.team_a[6]", "medium", False))
        self.assertEqual(suggestion.corrected, {"player_number": "10", "running_score": 13})
        self.assertEqual(suggestion.evidence["following_mark"]["points_after"], 2)
        self.assertEqual(len(result["progressive_score"]["team_a"]), 8)
        self.assertEqual(result["match_status"], "needs_review")

    def test_several_fitting_positions_are_low_alternatives(self) -> None:
        _, corrections = _run(_missing_free_throw_game())

        self.assertEqual(
            [(c.corrected, c.confidence) for c in corrections],
            [
                ({"player_number": "8", "running_score": 2}, "low"),
                ({"player_number": "8", "running_score": 5}, "low"),
            ],
        )


class _FakeReader:
    """Answers cell re-reads from a fixed table: (team_key, score) -> (marked, number)."""

    def __init__(self, cells: dict[tuple[str, int], tuple[bool, str | None]], *, fail: bool = False) -> None:
        self.cells = cells
        self.fail = fail
        self.queries: list[list[CellQuery]] = []

    def __call__(self, cells: list[CellQuery]) -> CellReadResult:
        self.queries.append(list(cells))
        if self.fail:
            raise RuntimeError("provider unavailable")
        readings = [
            CellReading(team_key, score, marked, number)
            for (team_key, score), (marked, number) in self.cells.items()
        ]
        return CellReadResult(readings, TokenUsage(30, 20, 50), provider="fake", model="reader")


def _reread(raw: dict[str, Any], reader: _FakeReader, mode: str = "apply"):
    outcome = CorrectionEngine(mode=mode).correct(_built(raw), cell_reader=reader)
    return ValidationEngine().validate(outcome.result), outcome


class ProgressiveCellRereadTest(unittest.TestCase):
    def test_reread_picks_the_only_position_that_matches(self) -> None:
        reader = _FakeReader({("team_b", 2): (False, None), ("team_b", 5): (True, "8")})

        result, outcome = _reread(_missing_free_throw_game(), reader)

        self.assertEqual(reader.queries, [[CellQuery("team_b", 2), CellQuery("team_b", 5)]])
        self.assertEqual(len(outcome.corrections), 1)
        chosen = outcome.corrections[0]
        self.assertEqual((chosen.field, chosen.confidence, chosen.applied), ("progressive_score.team_b[2]", "high", True))
        self.assertEqual(chosen.evidence["verification"]["previous_confidence"], "low")
        self.assertEqual(
            chosen.evidence["verification"]["rejected"],
            [{"rule": "progressive_missing_mark_from_box_score", "field": "progressive_score.team_b[1]",
              "corrected": {"player_number": "8", "running_score": 2}}],
        )
        self.assertNotIn("option", chosen.message.split("Confirmed")[0])
        self.assertIn("5 marked by #8", chosen.message)
        self.assertEqual(
            [(e["player_number"], e["running_score"]) for e in result["progressive_score"]["team_b"]],
            [("8", 1), ("5", 4), ("8", 5), ("5", 7)],
        )
        self.assertEqual(result["meta"]["correction_verification"],
                         {"cells": 2, "resolved": 1, "provider": "fake", "model": "reader"})
        self.assertIn("auto_correction", _warning_types(result))
        self.assertEqual(result["match_status"], "success")

    def test_readings_that_do_not_single_out_one_option_change_nothing(self) -> None:
        cases = {
            "both_marked": {("team_b", 2): (True, "8"), ("team_b", 5): (True, "8")},
            "other_player": {("team_b", 2): (False, None), ("team_b", 5): (True, "5")},
            "cell_missing": {("team_b", 5): (True, "8")},
            "number_unreadable": {("team_b", 2): (False, None), ("team_b", 5): (True, None)},
        }
        for label, cells in cases.items():
            with self.subTest(label):
                result, outcome = _reread(_missing_free_throw_game(), _FakeReader(cells))

                self.assertEqual([(c.confidence, c.applied) for c in outcome.corrections],
                                 [("low", False), ("low", False)])
                self.assertEqual(len(result["progressive_score"]["team_b"]), 3)
                self.assertEqual(result["meta"]["correction_verification"]["resolved"], 0)
                self.assertEqual(result["match_status"], "needs_review")

    def test_failed_reread_is_reported_and_keeps_suggestions(self) -> None:
        result, outcome = _reread(_missing_free_throw_game(), _FakeReader({}, fail=True))

        self.assertEqual([c.confidence for c in outcome.corrections], ["low", "low"])
        self.assertEqual([e["type"] for e in outcome.rule_errors], ["correction_verification_error"])
        self.assertIn("provider unavailable", result["meta"]["correction_verification"]["error"])

    def test_suggest_mode_upgrades_but_does_not_write(self) -> None:
        reader = _FakeReader({("team_b", 2): (False, None), ("team_b", 5): (True, "8")})

        result, outcome = _reread(_missing_free_throw_game(), reader, mode="suggest")

        self.assertEqual([(c.confidence, c.applied) for c in outcome.corrections], [("high", False)])
        self.assertEqual(len(result["progressive_score"]["team_b"]), 3)

    def test_reread_settles_a_misread_running_score(self) -> None:
        reader = _FakeReader({("team_a", 14): (False, None), ("team_a", 15): (True, "7")})

        result, outcome = _reread(_misread_running_score_game(), reader)

        fixed = [c for c in outcome.corrections if c.rule == "progressive_running_score_from_neighbors"]
        self.assertEqual([(c.corrected, c.confidence, c.applied) for c in fixed], [(15, "high", True)])
        self.assertEqual(result["progressive_score"]["team_a"][7]["running_score"], 15)

    def test_box_score_is_rebuilt_once_the_reread_repairs_the_progressive(self) -> None:
        # The box-score rule runs before the re-read and skips a progressive that does not
        # agree with the footer; the follow-up pass rebuilds Bea's row from the repaired one.
        reader = _FakeReader({("team_a", 14): (False, None), ("team_a", 15): (True, "7")})

        result, outcome = _reread(_misread_running_score_game(), reader)

        self.assertEqual(
            [(c.rule, c.field, c.confidence, c.applied) for c in outcome.corrections],
            [
                ("progressive_running_score_from_neighbors", "progressive_score.team_a[7].running_score", "high", True),
                ("box_score_from_progressive", "team_a.players[1].points", "high", True),
            ],
        )
        rebuilt = outcome.corrections[1]
        self.assertTrue(rebuilt.evidence["after_reread"])
        self.assertNotIn("after_reread", outcome.corrections[0].evidence)
        self.assertEqual(result["team_a"]["players"][1]["points"],
                         {"one_point": 0, "two_point": 3, "three_point": 0})
        self.assertEqual(_warning_types(result), ["auto_correction", "auto_correction"])
        self.assertEqual(result["match_status"], "success")

    def test_follow_up_pass_does_not_repeat_findings_or_errors(self) -> None:
        raw = _misread_running_score_game()
        raw["team_b"] = _missing_free_throw_game()["team_b"]
        raw["progressive_score"]["team_b"] = _missing_free_throw_game()["progressive_score"]["team_b"]
        raw["footer"] = copy.deepcopy(_missing_free_throw_game()["footer"])
        # Only the Panteras cells are read back, so the Mambas alternatives stay open.
        reader = _FakeReader({("team_a", 14): (False, None), ("team_a", 15): (True, "7")})
        engine = CorrectionEngine(mode="apply", rules=[_ExplodingRule(), *default_rules()])

        outcome = engine.correct(_built(raw), cell_reader=reader)

        self.assertEqual(
            [(c.rule, c.confidence, c.applied) for c in outcome.corrections],
            [
                ("progressive_running_score_from_neighbors", "high", True),
                ("progressive_missing_mark_from_box_score", "low", False),
                ("progressive_missing_mark_from_box_score", "low", False),
                ("box_score_from_progressive", "high", True),
            ],
        )
        self.assertEqual([e["rule"] for e in outcome.rule_errors], ["exploding"])
        self.assertEqual(len(reader.queries), 1)

    def test_suggest_mode_lists_the_follow_up_findings_without_writing(self) -> None:
        reader = _FakeReader({("team_a", 14): (False, None), ("team_a", 15): (True, "7")})

        result, outcome = _reread(_misread_running_score_game(), reader, mode="suggest")

        self.assertEqual([(c.rule, c.applied) for c in outcome.corrections], [
            ("progressive_running_score_from_neighbors", False),
            ("box_score_from_progressive", False),
        ])
        self.assertEqual(result["team_a"]["players"][1]["points"]["two_point"], 5)
        self.assertEqual(result["progressive_score"]["team_a"][7]["running_score"], 51)

    def test_reread_settles_which_mark_belongs_to_another_player(self) -> None:
        raw = _raw_game()
        raw["progressive_score"]["team_a"][8]["player_number"] = "10"  # Ana's free throw read as Cris'
        # Cris now has three 1-point marks for two in the box score: any of them could be Ana's.
        reader = _FakeReader({
            ("team_a", 5): (True, "10"),
            ("team_a", 13): (True, "10"),
            ("team_a", 16): (True, "4"),
        })

        result, outcome = _reread(raw, reader)

        self.assertEqual(reader.queries, [[CellQuery("team_a", 5), CellQuery("team_a", 13), CellQuery("team_a", 16)]])
        self.assertEqual([(c.field, c.corrected, c.applied) for c in outcome.corrections],
                         [("progressive_score.team_a[8].player_number", "4", True)])
        self.assertEqual(result["match_status"], "success")

    def test_reader_is_not_called_without_reconciling_alternatives(self) -> None:
        consistent = _FakeReader({})
        _reread(_raw_game(), consistent)

        raw = _raw_game()
        raw["progressive_score"]["team_a"][2]["player_number"] = None
        raw["progressive_score"]["team_a"][8]["player_number"] = None  # needs two moves, not one
        independent = _FakeReader({})
        result, outcome = _reread(raw, independent)

        self.assertEqual((consistent.queries, independent.queries), ([], []))
        self.assertNotIn("correction_verification", result["meta"])
        self.assertIsNone(outcome.verification.summary())

    def test_parse_cell_readings_maps_labels_and_skips_malformed_items(self) -> None:
        payload = {"cells": [
            {"team": "a", "running_score": 22, "marked": True, "player_number": " 12 "},
            {"team": "B", "running_score": "7", "marked": False, "player_number": "9"},
            {"team": "C", "running_score": 3, "marked": True, "player_number": None},
            {"team": "A", "running_score": 4, "marked": "yes", "player_number": None},
            "noise",
        ]}

        self.assertEqual(
            parse_cell_readings(payload),
            [CellReading("team_a", 22, True, "12"), CellReading("team_b", 7, False, None)],
        )
        self.assertEqual(parse_cell_readings({"cells": None}), [])


class _RecordingProvider(ModelProvider):
    def __init__(self, name: str) -> None:
        super().__init__(model_name=f"{name}-model", api_key="test-key")
        self.name = name
        self.calls: list[dict[str, Any]] = []

    def structured_completion(self, image_path, prompt, schema=None, max_tokens=4000):
        self.calls.append({"image": image_path.name, "prompt": prompt, "schema": schema, "max_tokens": max_tokens})
        return {"cells": []}, TokenUsage(10, 5, 15)

    def detect_bounding_boxes(self, image_path, prompt, schema, max_tokens=2000):
        return [], TokenUsage()


class _FakeCellExtractor:
    def __init__(self, value: dict[str, Any]) -> None:
        self.value = value
        self.calls: list[tuple[str, dict[str, list[int]]]] = []

    def read_progressive_cells(self, image_path: Path, cells_by_team: dict[str, list[int]]):
        self.calls.append((image_path.name, cells_by_team))
        return FallbackCallResult(value=self.value, usage=TokenUsage(30, 20, 50), provider="fake", model="reader")


class CorrectionRereadWiringTest(unittest.TestCase):
    _ANSWER = {"cells": [
        {"team": "B", "running_score": 2, "marked": False, "player_number": None},
        {"team": "B", "running_score": 5, "marked": True, "player_number": "8"},
    ]}

    def _toolbox(self, tmp: str, extractor: Any, *, verify: bool = True, image: bool = True):
        toolbox = OcrToolbox.__new__(OcrToolbox)
        with mock.patch.dict(os.environ, {}, clear=True):
            toolbox.config = PipelineConfig(
                cropper_provider="gemini",
                cropper_model="crop-model",
                extractor_provider="docstrange",
                extractor_model="extract-model",
                correction_verify=verify,
            )
        toolbox.extractor = extractor
        context = toolbox.create_context(Path("sheet.jpg"), Path(tmp), run_id="run_test")
        if image:
            context.output_dir.mkdir(parents=True, exist_ok=True)
            (context.output_dir / "progressive_score.png").write_bytes(b"png")
        return toolbox, context

    def test_correct_result_rereads_cells_and_counts_tokens(self) -> None:
        extractor = _FakeCellExtractor(self._ANSWER)
        with tempfile.TemporaryDirectory() as tmp:
            toolbox, context = self._toolbox(tmp, extractor)
            built = _built(_missing_free_throw_game())
            tokens_before = built["meta"]["total_tokens"]

            corrected = toolbox.correct_result(context, built)

        self.assertEqual(extractor.calls, [("progressive_score.png", {"B": [2, 5]})])
        self.assertEqual((corrected.data["verified_cells"], corrected.data["resolved_by_reread"]), (2, 1))
        self.assertEqual((corrected.usage.provider, corrected.usage.total_tokens), ("fake", 50))
        result = corrected.data["result"]
        self.assertEqual(result["meta"]["total_tokens"], tokens_before + 50)
        self.assertEqual(len(result["progressive_score"]["team_b"]), 4)

    def test_correct_result_skips_reread_when_disabled_or_without_image(self) -> None:
        for label, kwargs in {"disabled": {"verify": False}, "no_image": {"image": False}}.items():
            with self.subTest(label):
                extractor = _FakeCellExtractor(self._ANSWER)
                with tempfile.TemporaryDirectory() as tmp:
                    toolbox, context = self._toolbox(tmp, extractor, **kwargs)
                    corrected = toolbox.correct_result(context, _built(_missing_free_throw_game()))

                self.assertEqual(extractor.calls, [])
                self.assertIsNone(corrected.usage)
                self.assertEqual([c["confidence"] for c in corrected.data["result"]["corrections"]], ["low", "low"])

    def test_extractor_asks_only_for_the_cells_with_the_progressive_provider(self) -> None:
        default, progressive = _RecordingProvider("default"), _RecordingProvider("progressive")
        extractor = Extractor(default, section_providers={"progressive_score": progressive})

        call = extractor.read_progressive_cells(Path("progressive_score.png"), {"A": [7, 22], "B": [5]})

        self.assertEqual(default.calls, [])
        self.assertEqual(call.provider, "progressive")
        sent = progressive.calls[0]
        self.assertIn("- Equipo A: 7, 22\n- Equipo B: 5", sent["prompt"])
        self.assertEqual(sent["schema"], load_schema("progressive_cells"))
        self.assertEqual(sent["max_tokens"], PROGRESSIVE_CELLS_MAX_TOKENS)


class _MisbehavingSuggestionRule(CorrectionRule):
    name = "misbehaving"
    description = "Writes data but only reports a low-confidence suggestion"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        data["team_a"]["name"] = "overwritten"
        return [Correction(rule=self.name, field="team_a.name", original="panteras",
                           corrected="overwritten", message="test", confidence="low")]


class _ExplodingRule(CorrectionRule):
    name = "exploding"
    description = "Mutates data, then fails"

    def apply(self, data: dict[str, Any]) -> list[Correction]:
        data["team_a"]["name"] = "half-written"
        raise RuntimeError("boom")


class CorrectionEngineModesTest(unittest.TestCase):
    def _misread(self) -> dict[str, Any]:
        raw = _raw_game()
        raw["team_a"]["players"][1]["points"]["two_point"] = 5
        return raw

    def test_suggest_mode_lists_corrections_without_changing_data(self) -> None:
        result, corrections = _run(self._misread(), mode="suggest")

        self.assertEqual(len(corrections), 1)
        self.assertFalse(result["corrections"][0]["applied"])
        self.assertEqual(result["team_a"]["players"][1]["points"]["two_point"], 5)
        self.assertEqual(result["meta"]["correction_mode"], "suggest")
        self.assertNotIn("auto_correction", _warning_types(result))
        self.assertEqual(result["match_status"], "needs_review")

    def test_off_mode_skips_rules(self) -> None:
        result, corrections = _run(self._misread(), mode="off")

        self.assertEqual(corrections, [])
        self.assertEqual(result["corrections"], [])
        self.assertEqual(result["team_a"]["players"][1]["points"]["two_point"], 5)
        self.assertEqual(result["meta"]["correction_mode"], "off")

    def test_apply_mode_does_not_mutate_the_input(self) -> None:
        built = _built(self._misread())
        snapshot = copy.deepcopy(built)
        outcome = CorrectionEngine(mode="apply").correct(built)
        self.assertEqual(outcome.applied_count, 1)
        self.assertEqual(built["team_a"], snapshot["team_a"])

    def test_failing_rule_is_reported_and_leaves_no_partial_changes(self) -> None:
        engine = CorrectionEngine(mode="apply", rules=[_ExplodingRule(), *default_rules()])
        outcome = engine.correct(_built(self._misread()))

        self.assertEqual([e["rule"] for e in outcome.rule_errors], ["exploding"])
        self.assertEqual(outcome.result["team_a"]["name"], "panteras")
        self.assertEqual(outcome.applied_count, 1)

    def test_suggestion_only_rule_cannot_change_data(self) -> None:
        engine = CorrectionEngine(mode="apply", rules=[_MisbehavingSuggestionRule(), *default_rules()])
        outcome = engine.correct(_built(self._misread()))

        self.assertEqual(outcome.result["team_a"]["name"], "panteras")
        self.assertEqual([c.applied for c in outcome.corrections], [False, True])

    def test_invalid_mode_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            CorrectionEngine(mode="fix")  # type: ignore[arg-type]


class CorrectionModeConfigTest(unittest.TestCase):
    def _config(self, **kwargs: Any) -> PipelineConfig:
        return PipelineConfig(
            cropper_provider="gemini",
            cropper_model="crop-model",
            extractor_provider="docstrange",
            extractor_model="extract-model",
            **kwargs,
        )

    def test_default_is_apply_and_env_overrides_it(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(self._config().correction_mode, "apply")
        with mock.patch.dict(os.environ, {"OCR_CORRECTION_MODE": " Suggest "}, clear=True):
            self.assertEqual(self._config().correction_mode, "suggest")
            self.assertEqual(self._config(correction_mode="off").correction_mode, "off")

    def test_verify_defaults_on_and_env_overrides_it(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertTrue(self._config().correction_verify)
        with mock.patch.dict(os.environ, {"OCR_CORRECTION_VERIFY": "off"}, clear=True):
            self.assertFalse(self._config().correction_verify)
            self.assertTrue(self._config(correction_verify=True).correction_verify)
        with mock.patch.dict(os.environ, {"OCR_CORRECTION_VERIFY": "maybe"}, clear=True):
            with self.assertRaises(ValueError):
                self._config()

    def test_invalid_values_are_rejected(self) -> None:
        with mock.patch.dict(os.environ, {"OCR_CORRECTION_MODE": "always"}, clear=True):
            with self.assertRaises(ValueError):
                self._config()
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                self._config(correction_mode="fix")


if __name__ == "__main__":
    unittest.main()

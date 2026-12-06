"""Unit tests for the cross-section correction phase (correction/ + core_applied_corrections)."""
from __future__ import annotations

import copy
import os
import unittest
from typing import Any
from unittest import mock

from ocr_engine_core.config.pipeline_config import PipelineConfig
from ocr_engine_core.correction import Correction, CorrectionEngine, CorrectionRule, default_rules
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

        _, corrections = _run(raw)

        self.assertEqual(
            [(c.corrected, c.confidence) for c in corrections],
            [
                ({"player_number": "8", "running_score": 2}, "low"),
                ({"player_number": "8", "running_score": 5}, "low"),
            ],
        )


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

    def test_invalid_values_are_rejected(self) -> None:
        with mock.patch.dict(os.environ, {"OCR_CORRECTION_MODE": "always"}, clear=True):
            with self.assertRaises(ValueError):
                self._config()
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                self._config(correction_mode="fix")


if __name__ == "__main__":
    unittest.main()

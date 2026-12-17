"""Baseline checks: run without a GUI or third-party packages."""

import hashlib
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from copy import deepcopy
from itertools import product
from pathlib import Path
from unittest.mock import Mock, patch

GAME_DIR = Path(__file__).resolve().parents[1] / "MillionaireQuiz_Folder"
sys.path.insert(0, str(GAME_DIR))

from app import App  # noqa: E402
from data import db  # noqa: E402
from screens.game_screen import GameScreen  # noqa: E402
from lifelines.strategies import FiftyFiftyStrategy, LifelineContext  # noqa: E402


class DatabaseBaselineTests(unittest.TestCase):
    def setUp(self):
        self.work_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.work_dir.cleanup)
        self.db_path = Path(self.work_dir.name) / "nested" / "quiz.db"
        self.path_patch = patch.object(db, "DB_PATH", self.db_path)
        self.path_patch.start()
        self.addCleanup(self.path_patch.stop)
        self.sample_hash = hashlib.sha256(db.SAMPLE_DB_PATH.read_bytes()).hexdigest()
        db.init_db()

    def tearDown(self):
        self.assertEqual(
            hashlib.sha256(db.SAMPLE_DB_PATH.read_bytes()).hexdigest(),
            self.sample_hash,
            "Running tests must not modify the bundled sample DB",
        )

    def test_first_launch_copies_valid_baseline_database(self):
        self.assertTrue(self.db_path.is_file())
        self.assertNotEqual(self.db_path.resolve(), db.SAMPLE_DB_PATH.resolve())
        with closing(sqlite3.connect(self.db_path)) as conn:
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        self.assertEqual(db.total_questions(), 47)
        self.assertEqual(sum(count for _, count in db.stats_questions_by_level()), 47)

    def test_game_selects_ten_questions_in_expected_difficulty_order(self):
        questions = db.fetch_game_questions()
        self.assertEqual(len(questions), 10)
        self.assertEqual([q["level"] for q in questions], ["easy"]*3 + ["medium"]*3 + ["hard"]*3 + ["expert"])
        for question in questions:
            self.assertEqual(len(question["options"]), 4)
            self.assertIn(question["correct"], range(4))
            self.assertTrue(question["text"])

    def test_question_bank_add_edit_filter_delete(self):
        before = db.total_questions()
        db.add_question(
            "Baseline test question?",
            ["Red", "Blue", "Green", "Yellow"],
            1, "easy", "TestCategory",
        )
        self.assertEqual(db.total_questions(), before + 1)
        matches = db.list_questions("baseline test", "easy", "TestCategory")
        self.assertEqual(len(matches), 1)
        qid = matches[0]["id"]
        self.assertEqual(db.get_question_by_id(qid)["options"][1], "Blue")
        db.update_question(
            qid, "Edited baseline question?",
            ["One", "Two", "Three", "Four"],
            3, "medium", "TestCategory",
        )
        self.assertEqual(db.get_question_by_id(qid)["correct"], 3)
        self.assertEqual(len(db.list_questions("edited baseline", "medium", "TestCategory")), 1)
        db.delete_question(qid)
        self.assertIsNone(db.get_question_by_id(qid))
        self.assertEqual(db.total_questions(), before)

    def test_missing_difficulty_is_an_explicit_error(self):
        db._exec("DELETE FROM questions WHERE level = ?", ("expert",))
        with self.assertRaisesRegex(ValueError, "Not enough questions"):
            db.fetch_game_questions()

    def test_init_db_does_not_reset_existing_local_edits(self):
        db.add_question("Preserve local?", ["A", "B", "C", "D"], 2, "hard", "Local")
        db.init_db()
        self.assertEqual(len(db.list_questions("Preserve local?")), 1)


class LifelineBaselineTests(unittest.TestCase):
    def setUp(self):
        self.context = LifelineContext(FiftyFiftyStrategy())
        self.options = ["Berlin", "Paris", "Rome", "Madrid"]

    def test_5050_uses_once_and_keeps_correct_answer(self):
        first = self.context.use_lifeline(self.options, "Paris", True)
        self.assertEqual(len(first["visible_options"]), 2)
        self.assertIn("Paris", first["visible_options"])
        self.assertFalse(first["lifeline_available"])
        second = self.context.use_lifeline(self.options, "Paris", False)
        self.assertEqual(second["visible_options"], self.options)
        self.assertFalse(second["lifeline_available"])

    def test_5050_rejects_invalid_question_without_using_lifeline(self):
        result = self.context.use_lifeline(self.options, "London", True)
        self.assertEqual(result["message"], "Invalid question data.")
        self.assertTrue(result["lifeline_available"])


class _BehavioralFiftyFiftyFake:
    """An in-memory selection strategy for the shared slot contract."""

    def apply(self, options, correct_answer, lifeline_available):
        visible = list(options)
        if not lifeline_available:
            message = "50/50 lifeline has already been used."
        elif len(visible) != 4 or correct_answer not in visible:
            message = "Invalid question data."
        elif visible.count(correct_answer) != 1:
            message = "Invalid answer options."
        else:
            visible.remove(correct_answer)
            visible = [correct_answer, visible[0]]
            lifeline_available = False
            message = "50/50 lifeline used successfully."

        return {
            "visible_options": visible,
            "lifeline_available": lifeline_available,
            "message": message,
        }


class LifelineStrategyContractTests(unittest.TestCase):
    def assert_strategy_contract(self, strategy):
        context = LifelineContext(strategy)
        original_slots = [0, 1, 2, 3]
        used = "50/50 lifeline used successfully."
        cases = (
            (3, True, [3, 0], False, used),
            (0, True, [0, 1], False, used),
            (3, False, [0, 1, 2, 3], False, "50/50 lifeline has already been used."),
            (4, True, [0, 1, 2, 3], True, "Invalid question data."),
        )

        for correct, available, visible, remaining, message in cases:
            with self.subTest(correct=correct, available=available):
                slots = original_slots.copy()
                result = context.use_lifeline(slots, correct, available)

                self.assertEqual(result["visible_options"], visible)
                self.assertIs(result["lifeline_available"], remaining)
                self.assertEqual(result["message"], message)
                self.assertEqual(slots, original_slots)

    def test_strategy_contract_on_production(self):
        self.assert_strategy_contract(FiftyFiftyStrategy())

    def test_strategy_contract_on_behavioral_fake(self):
        self.assert_strategy_contract(_BehavioralFiftyFiftyFake())


class LifelineControllerTests(unittest.TestCase):
    def setUp(self):
        # Exercise the real session/controller without creating Tk widgets.
        self.app = App.__new__(App)
        self.app.game_run_id = 0
        self.app.player_name = "Synthetic player"
        self.app.reset_game()
        self.app.current_win = 100
        self.game = GameScreen.__new__(GameScreen)
        self.game.app = self.app
        self.game._loaded_run_id = None
        self.game._lifeline_context = LifelineContext(FiftyFiftyStrategy())
        self.game.render_question = Mock()
        self.questions = [
            {"text": "Synthetic question one", "options": ["A", "B", "C", "D"], "correct": 3},
            {"text": "Synthetic question two", "options": ["W", "X", "Y", "Z"], "correct": 2},
        ]
        self.fetch = self.enterContext(patch(
            "screens.game_screen.fetch_game_questions", return_value=self.questions
        ))
        self.game.on_show()
        self.token = self.game.current_question_token()
        self.assertIsNotNone(self.token)

    def game_state(self):
        return (
            self.app.player_name,
            self.app.current_index,
            self.app.current_win,
            self.app.lifeline_available,
            self.app.hidden_answer_indices,
            deepcopy(self.game.game_questions),
        )

    def test_success_and_repeat_keep_original_slots_and_game_data(self):
        before = self.game_state()
        with patch.object(
            self.game._lifeline_context,
            "use_lifeline",
            wraps=self.game._lifeline_context.use_lifeline,
        ) as strategy:
            self.assertIsNone(self.game.activate_5050(self.token))
            after = self.game_state()
            self.assertEqual(after, (*before[:3], False, frozenset({1, 2}), before[5]))
            self.assertIsInstance(self.game.activate_5050(self.token), str)
            self.assertEqual(self.game_state(), after)
            strategy.assert_called_once_with([0, 1, 2, 3], 3, True)

    def test_invalid_question_is_rejected_before_selecting_slots(self):
        valid = self.questions[0].copy()
        invalid = (
            {"options": ["A", "B", "C"]},
            {"options": ["A", "B", " C ", "C"]},
            {"options": ["A", "B", " ", "D"]},
            {"options": ["A", "B", None, "D"]},
            {"correct": True},
            {"correct": -1},
            {"correct": 4},
        )
        with patch.object(self.game._lifeline_context, "use_lifeline") as strategy:
            for change in invalid:
                with self.subTest(change=change):
                    self.questions[0] = valid | change
                    before = self.game_state()
                    self.assertIsInstance(self.game.activate_5050(self.token), str)
                    self.assertEqual(self.game_state(), before)
            strategy.assert_not_called()

    def test_missing_question_fields_preserve_state_and_skip_strategy(self):
        valid = self.questions[0].copy()
        for field in ("options", "correct"):
            with self.subTest(field=field), patch.object(
                self.game._lifeline_context, "use_lifeline"
            ) as strategy:
                self.questions[0] = {name: value for name, value in valid.items() if name != field}
                before = self.game_state()
                self.assertIsInstance(self.game.activate_5050(self.token), str)
                self.assertEqual(self.game_state(), before)
                strategy.assert_not_called()

    def test_trimmed_labels_are_case_sensitive_and_original_text_is_preserved(self):
        self.questions[0] = {
            "text": "Case-sensitive labels",
            "options": [" A ", "a", "C", "D"],
            "correct": 0,
            "level": "easy",
            "category": "Synthetic",
        }
        before = self.game_state()

        self.assertIsNone(self.game.activate_5050(self.token))

        player, index, winnings, available, hidden, questions = self.game_state()
        self.assertEqual((player, index, winnings), before[:3])
        self.assertIs(available, False)
        self.assertEqual(len(hidden), 2)
        self.assertLessEqual(hidden, {1, 2, 3})
        self.assertEqual(questions, before[-1])

    def test_selection_failure_preserves_state_and_allows_retry(self):
        before = self.game_state()

        def change_input_slots(slots, _correct, _available):
            slots.reverse()
            return {"visible_options": [3, 0], "lifeline_available": False, "message": "ok"}

        failures = (
            {"side_effect": RuntimeError("selection failed")},
            {"side_effect": change_input_slots},
            {"return_value": None},
            {"return_value": {"visible_options": [3, 3], "lifeline_available": False, "message": "ok"}},
            {"return_value": {"visible_options": [3, 0], "lifeline_available": False}},
            {"return_value": {"visible_options": [3, False], "lifeline_available": False, "message": "ok"}},
            {"return_value": {"visible_options": [1, 0], "lifeline_available": False, "message": "ok"}},
        )
        for failure in failures:
            with self.subTest(failure=failure), patch.object(
                self.game._lifeline_context, "use_lifeline", **failure
            ):
                self.assertIsInstance(self.game.activate_5050(self.token), str)
                self.assertEqual(self.game_state(), before)

        self.assertIsNone(self.game.activate_5050(self.token))
        self.assertFalse(self.app.lifeline_available)
        self.assertEqual(self.app.hidden_answer_indices, {1, 2})

    def test_redraw_next_question_and_reset_keep_correct_lifecycle(self):
        self.assertIsNone(self.game.activate_5050(self.token))
        self.game.on_show()
        self.fetch.assert_called_once()
        self.assertEqual(self.app.hidden_answer_indices, {1, 2})

        before = self.game_state()
        self.game.choose(1, self.token)
        self.assertEqual(self.game_state(), before)

        self.game.choose(3, self.token)
        self.assertEqual(self.app.current_index, 1)
        self.assertFalse(self.app.lifeline_available)
        self.assertEqual(self.app.hidden_answer_indices, set())
        next_token = self.game.current_question_token()
        self.assertNotEqual(next_token, self.token)
        before = self.game_state()
        self.game.choose(2, self.token)
        self.assertIsInstance(self.game.activate_5050(self.token), str)
        self.assertIsInstance(self.game.activate_5050(next_token), str)
        self.assertEqual(self.game_state(), before)

        self.app.reset_game()
        self.assertIsNone(self.game.current_question_token())
        self.fetch.return_value = deepcopy(self.questions)
        self.game.on_show()
        self.assertEqual(self.fetch.call_count, 2)
        self.assertIs(self.game.game_questions, self.fetch.return_value)
        self.assertTrue(self.app.lifeline_available)
        self.assertEqual(self.app.hidden_answer_indices, set())
        before = self.game_state()
        self.game.choose(3, self.token)
        self.assertIsInstance(self.game.activate_5050(self.token), str)
        self.assertEqual(self.game_state(), before)
        self.assertIsNone(self.game.activate_5050(self.game.current_question_token()))

    def test_h4_stale_activation_after_restart_does_not_call_strategy(self):
        stale_token = self.token
        self.app.reset_game()
        self.game.on_show()
        current_token = self.game.current_question_token()
        self.assertNotEqual(stale_token, current_token)
        before = self.game_state()

        context = self.game._lifeline_context
        with patch.object(context, "use_lifeline", wraps=context.use_lifeline) as select:
            self.assertIsInstance(self.game.activate_5050(stale_token), str)
            self.assertEqual(self.game_state(), before)
            select.assert_not_called()

            self.assertIsNone(self.game.activate_5050(current_token))
            select.assert_called_once_with([0, 1, 2, 3], 3, True)
            self.assertEqual(
                self.game_state(), (*before[:3], False, frozenset({1, 2}), before[5])
            )

    def test_h4_bounded_controller_sequences(self):
        # The contract table and prize amounts are independent of strategy output.
        transitions = {
            "activate": {"Ready": "Reduced", "Reduced": "Reduced", "Spent": "Spent"},
            "redraw": {"Ready": "Ready", "Reduced": "Reduced", "Spent": "Spent"},
            "choose_d": {"Ready": "Ready", "Reduced": "Spent", "Spent": "Spent"},
            "restart": {"Ready": "Ready", "Reduced": "Ready", "Spent": "Ready"},
        }
        availability_and_hidden = {
            "Ready": (True, frozenset()),
            "Reduced": (False, frozenset({1, 2})),
            "Spent": (False, frozenset()),
        }
        prizes_by_progress = (0, 10, 50, 100, 500)
        self.fetch.return_value = [
            {"text": f"H4 question {index}", "options": list("ABCD"), "correct": 3}
            for index in range(10)
        ]
        original_questions = deepcopy(self.fetch.return_value)
        player = self.app.player_name
        context = self.game._lifeline_context

        with patch.object(context, "use_lifeline", wraps=context.use_lifeline) as select:
            for length in range(5):
                for trace in product(transitions, repeat=length):
                    expected_run = self.app.game_run_id + 1
                    state, index = "Ready", 0
                    expected_selections, expected_loads = 0, 1
                    select.reset_mock()
                    self.fetch.reset_mock()
                    self.app.reset_game()
                    self.game.on_show()

                    for step in range(len(trace) + 1):
                        with self.subTest(trace=trace, step=step):
                            if step:
                                action = trace[step - 1]
                                token = (expected_run, index)
                                if action == "activate":
                                    rejection = self.game.activate_5050(token)
                                    if state == "Ready":
                                        self.assertIsNone(rejection)
                                        expected_selections += 1
                                        select.assert_called_with([0, 1, 2, 3], 3, True)
                                    else:
                                        self.assertIsInstance(rejection, str)
                                elif action == "redraw":
                                    self.game.on_show()
                                elif action == "choose_d":
                                    self.game.choose(3, token)
                                    index += 1
                                elif action == "restart":
                                    self.app.reset_game()
                                    self.game.on_show()
                                    expected_run += 1
                                    expected_loads += 1
                                    index = 0
                                state = transitions[action][state]

                            available, hidden = availability_and_hidden[state]
                            self.assertEqual(
                                self.game.current_question_token(), (expected_run, index)
                            )
                            self.assertEqual(
                                self.game_state(),
                                (player, index, prizes_by_progress[index], available,
                                 hidden, original_questions),
                            )
                            self.assertEqual(select.call_count, expected_selections)
                            self.assertEqual(self.fetch.call_count, expected_loads)

    def test_surviving_wrong_slot_still_ends_game_and_loses_winnings(self):
        result = Mock(spec=["set_result", "grid", "grid_remove", "tkraise"])
        self.app.frames = {"ResultScreen": result}
        self.assertIsNone(self.game.activate_5050(self.token))
        # The ADR's deterministic rule keeps original slot A alongside correct D.
        self.assertNotIn(0, self.app.hidden_answer_indices)
        self.game.choose(0, self.token)

        self.assertEqual(self.app.current_index, 0)
        self.assertEqual(self.app.current_win, 0)
        self.assertFalse(self.app.game_active)
        result.set_result.assert_called_once()
        self.assertEqual(result.set_result.call_args.args[0], "Game over")

    def test_finished_game_rejects_first_activation_before_selecting_slots(self):
        result = Mock(spec=["set_result", "grid", "grid_remove", "tkraise"])
        self.app.frames = {"ResultScreen": result}
        self.game.choose(0, self.token)  # Lose by selecting A while D is correct.
        result.set_result.assert_called_once()
        self.assertIsNone(self.game.current_question_token())
        self.assertTrue(self.app.lifeline_available)
        before = self.game_state()

        with patch.object(self.game._lifeline_context, "use_lifeline") as strategy:
            self.assertIsInstance(self.game.activate_5050(self.token), str)
            strategy.assert_not_called()
        self.assertEqual(self.game_state(), before)

    def test_leaving_game_rejects_late_activation_and_answer(self):
        self.app.frames = {"MainMenu": Mock(spec=["grid", "grid_remove", "tkraise"])}
        self.app.show("MainMenu")
        self.assertIsNone(self.game.current_question_token())
        before = self.game_state()
        self.game.on_show()
        self.fetch.assert_called_once()
        self.game.choose(3, self.token)
        self.assertIsInstance(self.game.activate_5050(self.token), str)
        self.assertEqual(self.game_state(), before)


if __name__ == "__main__":
    unittest.main()

"""Exercise Tkinter in an actual display with temporary data (no dialogs)."""

import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "MillionaireQuiz_Folder"))


def assert_focus_cycle(app, screen_name, required=(), excluded=()):
    """Check real Tk forward and backward traversal within the visible page."""
    app.update()
    screen = app.frames[screen_name]
    current = str(app)
    cycle = []
    for _ in range(100):
        current = str(app.tk.call("tk_focusNext", current))
        if current in cycle:
            break
        assert current.startswith(str(screen) + "."), (
            f"Tab reached a covered screen while {screen_name} was active: {current}"
        )
        cycle.append(current)
    else:
        raise AssertionError("Tab traversal did not close its cycle")
    assert cycle
    for widget in required:
        assert str(widget) in cycle
    for widget in excluded:
        assert str(widget) not in cycle
    for index, widget in enumerate(cycle):
        assert str(app.tk.call("tk_focusPrev", widget)) == cycle[index - 1]
    for page in app.frames.values():
        assert bool(page.winfo_ismapped()) == (page is screen)
    return cycle


def exercise_lifeline_controller(app, db):
    db.add_question("Controller smoke question", ["A", "B", "C", "D"], 3, "easy", "Smoke")
    question_id = db.list_questions("Controller smoke question")[0]["id"]
    question = db.get_question_by_id(question_id)
    questions = [question, *db.fetch_game_questions()[1:]]
    database_before = db.DB_PATH.read_bytes()
    game = app.frames["GameScreen"]
    app.reset_game()
    with (
        patch("screens.game_screen.fetch_game_questions", return_value=questions) as fetch,
        patch.object(app, "report_callback_exception") as callback_errors,
    ):
        app.show("GameScreen")
        token = game.current_question_token()
        before = (app.current_index, app.current_win, tuple(question["options"]))

        def check_lifeline_layout():
            app.geometry("760x550")
            app.deiconify()
            app.update()
            width, height = app.winfo_width(), app.winfo_height()
            assert (width, height) == (760, 550)
            rectangles = []
            for widget in (game.lifeline_btn, game.lifeline_status):
                assert widget.winfo_ismapped()
                x = widget.winfo_rootx() - app.winfo_rootx()
                y = widget.winfo_rooty() - app.winfo_rooty()
                w, h = widget.winfo_width(), widget.winfo_height()
                assert w >= widget.winfo_reqwidth()
                assert h >= widget.winfo_reqheight()
                assert 0 <= x and x + w <= width
                assert 0 <= y and y + h <= height
                rectangles.append((x, y, w, h))
            bx, by, bw, bh = rectangles[0]
            sx, sy, sw, _ = rectangles[1]
            assert sy > by + bh
            assert bx <= sx + sw / 2 <= bx + bw

        check_lifeline_layout()
        assert str(game.lifeline_btn.cget("state")) == "normal"
        cycle = assert_focus_cycle(app, "GameScreen", [*game.answer_buttons, game.lifeline_btn])
        assert cycle[0] == str(game.answer_buttons[0])

        invalid_question = {**question, "options": ["A", " A ", "C", "D"]}
        questions[0] = invalid_question
        game.render_question()
        with patch.object(game._lifeline_context, "use_lifeline") as strategy:
            game.lifeline_btn.invoke()
            strategy.assert_not_called()
        assert game.lifeline_status.cget("text") == "Invalid question data."
        check_lifeline_layout()
        assert app.lifeline_available and not app.hidden_answer_indices
        assert [button.cget("text") for button in game.answer_buttons] == invalid_question["options"]
        assert all(str(button.cget("state")) == "normal" for button in game.answer_buttons)
        questions[0] = question
        game.render_question()

        with patch.object(
            game._lifeline_context, "use_lifeline",
            side_effect=RuntimeError("Synthetic selection failure"),
        ):
            game.lifeline_btn.invoke()
        assert app.lifeline_available and not app.hidden_answer_indices
        assert all(str(button.cget("state")) == "normal" for button in game.answer_buttons)
        assert [button.cget("text") for button in game.answer_buttons] == question["options"]
        assert "try again" in game.lifeline_status.cget("text").lower()
        check_lifeline_layout()
        assert (app.current_index, app.current_win, tuple(question["options"])) == before

        with patch.object(
            game._lifeline_context, "use_lifeline", wraps=game._lifeline_context.use_lifeline,
        ) as strategy:
            game.lifeline_btn.invoke()
            assert game.lifeline_btn.cget("text") == "50/50 used"
            assert str(game.lifeline_btn.cget("state")) == "disabled"
            check_lifeline_layout()
            assert_focus_cycle(
                app, "GameScreen", [game.answer_buttons[0], game.answer_buttons[3]],
                [game.lifeline_btn, game.answer_buttons[1], game.answer_buttons[2]],
            )
            game.lifeline_btn.invoke()
            game.use_5050(token)
            strategy.assert_called_once_with([0, 1, 2, 3], 3, True)
        assert (app.current_index, app.current_win, tuple(question["options"])) == before
        assert not app.lifeline_available and app.hidden_answer_indices == {1, 2}
        game.on_show()
        fetch.assert_called_once()
        assert [button.cget("text") for button in game.answer_buttons] == ["A", "", "", "D"]
        assert [str(button.cget("state")) for button in game.answer_buttons] == [
            "normal", "disabled", "disabled", "normal",
        ]
        game.answer_buttons[1].invoke()
        assert app.current_index == 0
        game.answer_buttons[3].invoke()
        callback_errors.assert_not_called()
        assert app.current_index == 1
        assert not app.lifeline_available and not app.hidden_answer_indices
        assert [button.cget("text") for button in game.answer_buttons] == questions[1]["options"]
        assert all(str(button.cget("state")) == "normal" for button in game.answer_buttons)
        assert str(game.lifeline_btn.cget("state")) == "disabled"
        assert_focus_cycle(app, "GameScreen", game.answer_buttons, [game.lifeline_btn])

        wrong_slot = (questions[1]["correct"] + 1) % 4
        game.answer_buttons[wrong_slot].invoke()
        assert not app.game_active

        assert_focus_cycle(app, "ResultScreen")
        app.frames["ResultScreen"].play_again()
        assert_focus_cycle(app, "StartGame")
        start = app.frames["StartGame"]
        start.name_var.set("Frontend smoke")
        start.start()
        assert game.current_question_token() != token
        assert app.lifeline_available and not app.hidden_answer_indices
        assert game.lifeline_btn.cget("text") == "50/50"
        assert str(game.lifeline_btn.cget("state")) == "normal"
        assert all(str(button.cget("state")) == "normal" for button in game.answer_buttons)
        game.lifeline_btn.invoke()
        assert not app.lifeline_available and app.hidden_answer_indices == {1, 2}

        for expected_index in range(3):
            slot = questions[expected_index]["correct"]
            game.answer_buttons[slot].invoke()
            assert app.current_index == expected_index + 1
        assert app.current_win == 100
        assert str(game.take_btn.cget("state")) == "normal"
        game.take_btn.invoke()
        assert not app.game_active
        assert "€100" in app.frames["ResultScreen"].msg_lbl.cget("text")
        assert db.DB_PATH.read_bytes() == database_before
        callback_errors.assert_not_called()

        def click_label(screen, label):
            pending = [screen]
            while pending:
                widget = pending.pop()
                if widget.winfo_class() == "Button" and widget.cget("text") == label:
                    widget.invoke()
                    return
                pending.extend(widget.winfo_children())
            raise AssertionError(f"Button not found: {label}")

        # H3-02/H3-08: original widget positions and surviving wrong answer.
        result = app.frames["ResultScreen"]
        click_label(result, "Play again")
        start.name_var.set("H3 Frontend")
        click_label(start, "Start")
        original_buttons = tuple(game.answer_buttons)
        positions = [
            (button.grid_info()["row"], button.grid_info()["column"])
            for button in original_buttons
        ]
        assert positions == [(0, 0), (0, 1), (1, 0), (1, 1)]
        questions_before = [
            {**item, "options": list(item["options"])}
            for item in game.game_questions
        ]
        game.lifeline_btn.invoke()
        assert [button.cget("text") for button in game.answer_buttons] == ["A", "", "", "D"]
        assert tuple(game.answer_buttons) == original_buttons
        assert [
            (button.grid_info()["row"], button.grid_info()["column"])
            for button in game.answer_buttons
        ] == positions
        assert game.game_questions == questions_before
        game.answer_buttons[0].invoke()
        assert not app.game_active
        assert app.current_index == 0 and app.current_win == 0
        assert result.title_lbl.cget("text") == "Game over"
        assert "Wrong answer" in result.msg_lbl.cget("text")

        # H3-05: restart through the actual Menu / Start Game / Start callbacks.
        click_label(result, "Play again")
        click_label(start, "Start")
        game.lifeline_btn.invoke()
        used_token = game.current_question_token()
        fetches_before = fetch.call_count
        click_label(game, "Menu")
        assert not app.game_active
        assert_focus_cycle(app, "MainMenu")
        click_label(app.frames["MainMenu"], "Start Game")
        assert_focus_cycle(app, "StartGame")
        click_label(start, "Start")
        assert_focus_cycle(app, "GameScreen", [*game.answer_buttons, game.lifeline_btn])
        assert fetch.call_count == fetches_before + 1
        assert game.current_question_token() != used_token
        assert app.lifeline_available and not app.hidden_answer_indices
        assert str(game.lifeline_btn.cget("state")) == "normal"
        assert game.lifeline_btn.cget("text") == "50/50"
        assert [button.cget("text") for button in game.answer_buttons] == question["options"]
        assert all(str(button.cget("state")) == "normal" for button in game.answer_buttons)
        game.lifeline_btn.invoke()
        assert not app.lifeline_available and app.hidden_answer_indices == {1, 2}
        assert db.DB_PATH.read_bytes() == database_before
        callback_errors.assert_not_called()
    print("H5 focus smoke PASS: current-screen Tab / Shift+Tab / disabled slots / restart")
    print("H4 layout smoke PASS: available / invalid input / retry feedback / used")
    print("H3 Frontend smoke PASS: original slots / surviving wrong answer / menu restart")
    print("Frontend 50/50 UI smoke PASS: validation / error / retry / repeat / progression / replay / cash-out / unchanged SQLite")


def exercise_app():
    from app import App
    from data import db

    app = App()
    try:
        app.withdraw()  # General smoke stays hidden; H4 layout checks map the window.
        app.update_idletasks()
        assert set(app.frames) == {
            "MainMenu", "StartGame", "GameScreen", "ResultScreen", "QuestionBank", "QuestionForm", "Statistics"
        }

        app.show("StartGame")
        start = app.frames["StartGame"]
        start.name_var.set("Smoke test")
        start.start()
        game = app.frames["GameScreen"]
        assert len(game.game_questions) == 10
        assert app.current_index == 0
        # Three correct answers unlock taking the money.
        for _ in range(3):
            q = game.game_questions[app.current_index]
            game.choose(q["correct"])
        assert app.current_win == 100 and app.current_index == 3
        assert str(game.take_btn["state"]) == "normal"
        game.take_money()
        assert "€100" in app.frames["ResultScreen"].msg_lbl["text"]

        # Wrong answer loses winnings, then a fresh run can win the game.
        app.reset_game()
        app.show("GameScreen")
        q = game.game_questions[0]
        game.choose((q["correct"] + 1) % 4)
        assert app.current_win == 0
        assert "Wrong answer" in app.frames["ResultScreen"].msg_lbl["text"]
        app.reset_game()
        app.show("GameScreen")
        for _ in range(10):
            q = game.game_questions[app.current_index]
            game.choose(q["correct"])
        assert app.current_win == 1_000_000
        assert "Congratulations" in app.frames["ResultScreen"].msg_lbl["text"]

        # Administrative and statistics screens use the same isolated real DB.
        app.show("Statistics")
        stats = app.frames["Statistics"]
        assert "47" in str(stats.total_lbl["text"])
        app.show("QuestionBank")
        bank = app.frames["QuestionBank"]
        assert len(bank.tree.get_children()) == 47
        bank.add()
        form = app.frames["QuestionForm"]
        form.text_var.set("GUI smoke question")
        for var, value in zip(form.opt_vars, ["A", "B", "C", "D"]):
            var.set(value)
        form.correct_var.set(2)
        form.level_var.set("easy")
        form.category_var.set("Smoke")
        form.save()
        assert db.total_questions() == 48
        match = db.list_questions("GUI smoke question")[0]
        qid = match["id"]
        bank.tree.selection_set(bank.tree.get_children()[0])
        bank.edit()
        form.text_var.set("GUI smoke edited")
        form.save()
        assert db.get_question_by_id(qid)["text"] == "GUI smoke edited"
        bank.tree.selection_set(bank.tree.get_children()[0])
        with patch("screens.question_bank.messagebox.askyesno", return_value=True):
            bank.delete()
        assert db.total_questions() == 47
        exercise_lifeline_controller(app, db)
        print("GUI smoke PASS: start / answers / take money / loss / win / admin CRUD / statistics")
    finally:
        app.destroy()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        os.environ["MILLIONAIRE_DB_PATH"] = str(Path(d) / "quiz.db")
        exercise_app()

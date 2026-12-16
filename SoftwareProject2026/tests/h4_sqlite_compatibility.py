"""Check the real H4 SQLite adapter against a synthetic H3 release fixture."""

import io
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from contextlib import closing
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock, patch

H3_SHA = "d75a1be080acc51f697030d42e19ef9aaaa6b393"
DATA_DIR = "SoftwareProject2026/MillionaireQuiz_Folder/data"
LEVELS = ["easy"] * 3 + ["medium"] * 3 + ["hard"] * 3 + ["expert"]
OPTIONS = list("ABCD")
H4_APP = Path(__file__).resolve().parents[1] / "MillionaireQuiz_Folder"
MISSING_EXPERT = (
    "Not enough questions in DB. Need: easy>=3, medium>=3, hard>=3, expert>=1."
)

PRODUCE_H3_FIXTURE = """
import sys
from pathlib import Path

expected = Path(sys.argv[1])
sys.path.insert(0, str(expected.parent.parent))
from data import db

print("Expected H3 adapter:", expected, flush=True)
print("Imported H3 adapter:", db.__file__, flush=True)
# Windows can use short and long paths for the same temporary directory.
if not db.__file__ or not expected.samefile(db.__file__):
    raise RuntimeError("Imported adapter differs from the H3 export")
db.DB_PATH.touch(exist_ok=False)
db.init_db()
for question in db.list_questions():
    db.delete_question(question["id"])
for level, count in (("easy", 3), ("medium", 3), ("hard", 3), ("expert", 1)):
    for number in range(count):
        db.add_question(f"H4 {level} {number}", list("ABCD"), 3, level, "Synthetic")
assert db.total_questions() == 10
"""


def create_h3_fixture(repo, temp, fixture):
    archive = subprocess.check_output([
        "git", "-C", str(repo), "archive", "--format=zip", H3_SHA, "--",
        f"{DATA_DIR}/db.py", f"{DATA_DIR}/questions_bank.py",
    ])
    with zipfile.ZipFile(io.BytesIO(archive)) as source:
        source.extractall(temp)

    adapter = temp / DATA_DIR / "db.py"
    subprocess.run(
        [sys.executable, "-I", "-B", "-c", PRODUCE_H3_FIXTURE, str(adapter)],
        cwd=adapter.parent.parent,
        env={**os.environ, "MILLIONAIRE_DB_PATH": str(fixture)},
        check=True,
    )
    print(f"H3 fixture created with release adapter {H3_SHA}: 10 synthetic rows",
          flush=True)


def snapshot(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as conn:
        schema = conn.execute(
            "SELECT name, sql FROM sqlite_master WHERE type = 'table' ORDER BY name"
        ).fetchall()
        rows = conn.execute("SELECT * FROM questions ORDER BY id").fetchall()
    return schema, rows


def check_game_questions(db):
    questions = db.fetch_game_questions()
    assert [q["level"] for q in questions] == LEVELS
    expected_text = {
        f"H4 {level} {number}"
        for level, count in Counter(LEVELS).items()
        for number in range(count)
    }
    assert {q["text"] for q in questions} == expected_text
    for q in questions:
        assert q["text"].startswith(f'H4 {q["level"]} ')
        assert q["options"] == OPTIONS and q["correct"] == 3
        assert q["category"] == "Synthetic"


def check_h4(temp, fixture):
    positive = temp / "h4-compatible.db"
    negative = temp / "h4-missing-expert.db"
    original_bytes = fixture.read_bytes()
    shutil.copyfile(fixture, positive)
    shutil.copyfile(fixture, negative)

    os.environ["MILLIONAIRE_DB_PATH"] = str(positive)
    sys.path.insert(0, str(H4_APP))
    from data import db

    assert Path(db.__file__).resolve() == H4_APP / "data/db.py"
    assert db.DB_PATH == positive
    old_schema, old_rows = snapshot(fixture)
    assert [row[0] for row in old_schema] == ["questions", "sqlite_sequence"]
    assert Counter(row[7] for row in old_rows) == Counter(LEVELS)
    assert all(row[2:7] == ("A", "B", "C", "D", 3) for row in old_rows)

    db.init_db()
    check_game_questions(db)
    assert snapshot(positive) == (old_schema, old_rows)
    assert positive.read_bytes() == original_bytes
    print("H4 old-data PASS: 10 questions in 3/3/3/1 level order; schema, rows and bytes unchanged")

    db.DB_PATH = negative
    [expert] = db.list_questions(level="expert")
    db.delete_question(expert["id"])
    before = snapshot(negative)
    assert before == (old_schema, [row for row in old_rows if row[0] != expert["id"]])
    before_bytes = negative.read_bytes()
    try:
        db.fetch_game_questions()
    except ValueError as error:
        assert str(error) == MISSING_EXPERT, str(error)
        print(f"H4 negative PASS: {error}")
    else:
        raise AssertionError("Expected ValueError when no expert question is available")
    assert snapshot(negative) == before
    assert negative.read_bytes() == before_bytes
    assert fixture.read_bytes() == original_bytes
    print("H4 negative state PASS: 9 rows; failed read left schema, rows and bytes unchanged")


def check_h5_trust(temp, fixture):
    """Check that an invalid stored question cannot spend the lifeline."""
    from app import App
    from data import db
    from lifelines.strategies import FiftyFiftyStrategy, LifelineContext
    from screens.game_screen import GameScreen

    trust_db = temp / "h5-trust.db"
    original_bytes = fixture.read_bytes()
    shutil.copyfile(fixture, trust_db)
    title = "H4 easy 0"
    invalid_options = ["A", " A ", "C", "D"]
    context = LifelineContext(FiftyFiftyStrategy())

    with patch.object(db, "DB_PATH", trust_db):
        [stored] = db.list_questions(keyword=title, level="easy", category="Synthetic")
        question_id = stored["id"]
        db.update_question(question_id, title, invalid_options, 3, "easy", "Synthetic")
        before_db = snapshot(trust_db)
        before_bytes = trust_db.read_bytes()

        app = App.__new__(App)
        app.game_run_id = 0
        app.reset_game()
        game = GameScreen.__new__(GameScreen)
        game.app = app
        game._loaded_run_id = None
        game._lifeline_context = context
        game.render_question = Mock()
        game.on_show()
        index = next(i for i, question in enumerate(game.game_questions) if question["text"] == title)
        app.current_index = index
        token = game.current_question_token()
        questions_before = deepcopy(game.game_questions)
        assert game.game_questions[index]["options"] == invalid_options
        assert token is not None

        with patch.object(context, "use_lifeline", wraps=context.use_lifeline) as select:
            assert game.activate_5050(token) == "Invalid question data."
            select.assert_not_called()
            assert app.lifeline_available and not app.hidden_answer_indices
            assert game.current_question_token() == token and app.current_win == 0
            assert game.game_questions == questions_before
            assert snapshot(trust_db) == before_db and trust_db.read_bytes() == before_bytes

            db.update_question(question_id, title, OPTIONS, 3, "easy", "Synthetic")
            corrected = db.get_question_by_id(question_id)
            assert corrected is not None and corrected["options"] == OPTIONS
            game.game_questions[index] = corrected
            valid_db = snapshot(trust_db)
            valid_bytes = trust_db.read_bytes()
            valid_questions = deepcopy(game.game_questions)

            assert game.activate_5050(token) is None
            select.assert_called_once_with([0, 1, 2, 3], 3, True)
            assert not app.lifeline_available and app.hidden_answer_indices == {1, 2}
            assert game.current_question_token() == token and app.current_win == 0
            assert game.game_questions == valid_questions
            assert snapshot(trust_db) == valid_db and trust_db.read_bytes() == valid_bytes

    assert fixture.read_bytes() == original_bytes
    print("H5 trust PASS: stored duplicate rejected, corrected retry accepted, SQLite unchanged by activation")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -B tests/h4_sqlite_compatibility.py <git-repository>")
    with tempfile.TemporaryDirectory(prefix="millionaire-h4-sqlite-") as directory:
        temp = Path(directory)
        fixture = temp / "h3-original.db"
        create_h3_fixture(Path(sys.argv[1]).resolve(), temp, fixture)
        check_h4(temp, fixture)
        check_h5_trust(temp, fixture)
    assert not temp.exists()
    print("H4 fixture cleanup PASS")

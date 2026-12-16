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
from pathlib import Path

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


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -B tests/h4_sqlite_compatibility.py <git-repository>")
    with tempfile.TemporaryDirectory(prefix="millionaire-h4-sqlite-") as directory:
        temp = Path(directory)
        fixture = temp / "h3-original.db"
        create_h3_fixture(Path(sys.argv[1]).resolve(), temp, fixture)
        check_h4(temp, fixture)
    assert not temp.exists()
    print("H4 fixture cleanup PASS")

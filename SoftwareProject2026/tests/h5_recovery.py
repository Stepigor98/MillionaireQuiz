"""Rehearse SQLite restore and application rollback on disposable artifacts."""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

APP_PATH = Path("SoftwareProject2026/MillionaireQuiz_Folder")
REQUIREMENTS = Path("SoftwareProject2026/requirements.txt")
H3_SHA = "d75a1be080acc51f697030d42e19ef9aaaa6b393"
LEVEL_COUNTS = (("easy", 3), ("medium", 3), ("hard", 3), ("expert", 1))
LEVELS = [level for level, count in LEVEL_COUNTS for _ in range(count)]
OPTIONS = list("ABCD")


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(path, content):
    with path.open("x", encoding="utf-8") as file:
        json.dump(content, file, indent=2)
        file.write("\n")


def database_uri(path, mode):
    return path.resolve(strict=True).as_uri() + f"?mode={mode}"


def snapshot(path):
    with closing(sqlite3.connect(database_uri(path, "ro"), uri=True)) as connection:
        integrity = connection.execute("PRAGMA integrity_check").fetchall()
        if integrity != [("ok",)]:
            raise RuntimeError(f"SQLite integrity check failed for {path}: {integrity}")
        return {
            "integrity_check": "ok",
            "user_version": connection.execute("PRAGMA user_version").fetchone()[0],
            "schema": connection.execute(
                "SELECT type, name, tbl_name, sql FROM sqlite_master ORDER BY name"
            ).fetchall(),
            "question_columns": connection.execute("PRAGMA table_info(questions)").fetchall(),
            "sequences": connection.execute("SELECT * FROM sqlite_sequence ORDER BY name").fetchall(),
            "rows": connection.execute("SELECT * FROM questions ORDER BY id").fetchall(),
        }


def sqlite_backup(source, target):
    # Exclusive creation prevents restore from overwriting any existing file.
    source_uri = database_uri(source, "ro")
    target.touch(exist_ok=False)
    with closing(sqlite3.connect(source_uri, uri=True)) as reader:
        with closing(sqlite3.connect(database_uri(target, "rw"), uri=True)) as writer:
            reader.backup(writer)


def export_artifact(repo, revision, directory):
    directory.mkdir()
    archive = directory / "source.zip"
    subprocess.run(
        [
            "git", "-C", str(repo), "archive", "--format=zip", f"--output={archive}",
            revision, "--", f":(glob){APP_PATH.as_posix()}/**/*.py", REQUIREMENTS.as_posix(),
        ],
        check=True,
    )
    with ZipFile(archive) as source:
        if source.comment != revision.encode("ascii"):
            raise RuntimeError(f"Archive commit does not match {revision}")
        source.extractall(directory)
    provenance = {
        "commit": revision,
        "archive_sha256": file_hash(archive),
        "requirements_sha256": file_hash(directory / REQUIREMENTS),
        "python": sys.version.split()[0],
        "sqlite": sqlite3.sqlite_version,
    }
    write_manifest(directory / "artifact.json", provenance)
    print(f"Artifact {directory.name}: {revision}, SHA-256 {provenance['archive_sha256']}", flush=True)
    return provenance


def run_worker(action, artifact, database, layout):
    provenance = json.loads((artifact / "artifact.json").read_text(encoding="utf-8"))
    archive = artifact / "source.zip"
    if file_hash(archive) != provenance["archive_sha256"]:
        raise RuntimeError("Artifact archive changed")
    with ZipFile(archive) as source:
        if source.comment != provenance["commit"].encode("ascii"):
            raise RuntimeError("Artifact identity changed")
        for member in source.infolist():
            if not member.is_dir() and (artifact / member.filename).read_bytes() != source.read(member):
                raise RuntimeError(f"Extracted file changed: {member.filename}")
    subprocess.run(
        [sys.executable, "-I", "-B", __file__, "_worker", action,
         str(artifact / APP_PATH), str(database), layout],
        check=True,
    )


def seed_questions(db):
    db.DB_PATH.touch(exist_ok=False)
    db.init_db()
    seeded = db.list_questions()
    first_id = max(question["id"] for question in seeded) + 1
    for question in seeded:
        db.delete_question(question["id"])
    expected = []
    for level, count in LEVEL_COUNTS:
        for index in range(count):
            text = f"Recovery {level} {index}"
            db.add_question(text, OPTIONS, 3, level, "Synthetic")
            expected.append((first_id + len(expected), text, *OPTIONS, 3, level, "Synthetic"))
    assert snapshot(db.DB_PATH)["rows"] == expected
    print(f"Fixture PASS: 10 questions, IDs {first_id} to {first_id + 9}, key D", flush=True)


def exercise_app(app_class, layout):
    app = app_class()
    try:
        app.withdraw()
        app.geometry("760x550")
        app.show("StartGame")
        start = app.frames["StartGame"]
        start.name_var.set("Recovery rehearsal")
        start.start()
        game = app.frames["GameScreen"]
        assert [question["level"] for question in game.game_questions] == LEVELS
        grouped = game.lifeline_btn.master is game.lifeline_status.master
        assert grouped == (layout == "grouped")
        assert app.lifeline_available and app.current_index == app.current_win == 0
        game.lifeline_btn.invoke()
        assert [button.cget("text") for button in game.answer_buttons] == ["A", "", "", "D"]
        assert app.hidden_answer_indices == {1, 2}
        assert str(game.lifeline_btn.cget("state")) == "disabled"
        game.lifeline_btn.invoke()
        assert app.hidden_answer_indices == {1, 2}
        assert app.current_index == app.current_win == 0
        game.answer_buttons[3].invoke()
        assert (app.current_index, app.current_win) == (1, 10)
        assert not app.lifeline_available and not app.hidden_answer_indices
        assert [button.cget("text") for button in game.answer_buttons] == OPTIONS
        game.answer_buttons[0].invoke()
        assert not app.game_active and app.current_win == 0
        app.frames["ResultScreen"].play_again()
        start.name_var.set("Recovery rehearsal")
        start.start()
        assert app.game_active and app.lifeline_available and not app.hidden_answer_indices
        print(f"App smoke PASS: {layout}, 50/50, progression and replay", flush=True)
    finally:
        app.destroy()


def worker(action, app_path, database, layout):
    app_path = Path(app_path).resolve(strict=True)
    database = Path(database).resolve()
    lab = app_path.parents[2]
    if (
        lab.parent != Path(tempfile.gettempdir()).resolve()
        or not lab.name.startswith("MQ-H5-recovery-")
        or not database.is_relative_to(lab)
    ):
        raise RuntimeError("The application and database must be in the same recovery lab.")
    if action == "smoke" and not database.is_file():
        raise FileNotFoundError(database)
    os.environ["MILLIONAIRE_DB_PATH"] = str(database)
    sys.path.insert(0, str(app_path))
    from data import db

    if Path(db.__file__).resolve() != app_path / "data/db.py" or db.DB_PATH != database:
        raise RuntimeError("Unexpected adapter or database path")
    print(f"Adapter: {db.__file__}, store: {db.DB_PATH}", flush=True)
    if action == "seed":
        seed_questions(db)
    elif action == "smoke":
        import app

        if Path(app.__file__).resolve() != app_path / "app.py":
            raise RuntimeError("Unexpected application path")
        exercise_app(app.App, layout)
    else:
        raise ValueError(f"Unknown worker action: {action}")


def restore(repo, revision, lab):
    artifact = lab / "current"
    provenance = export_artifact(repo, revision, artifact)
    for folder in ("original", "backup", "restored"):
        (lab / folder).mkdir()
    original = lab / "original/source.db"
    backup = lab / "backup/backup.db"
    target = lab / "restored/target.db"
    run_worker("seed", artifact, original, "grouped")
    expected = snapshot(original)
    original_hash = file_hash(original)
    write_manifest(lab / "source-manifest.json", {
        "artifact": provenance, "database": str(original), "sha256": original_hash,
        "expected_rows": 10, "level_counts": dict(LEVEL_COUNTS), "snapshot": expected,
    })

    sqlite_backup(original, backup)
    backup_hash = file_hash(backup)
    assert snapshot(backup) == expected
    print(f"Backup PASS: {backup}, SHA-256 {backup_hash}", flush=True)
    sqlite_backup(backup, target)
    assert snapshot(target) == expected
    target_hash = file_hash(target)
    run_worker("smoke", artifact, target, "grouped")
    for database, digest in ((original, original_hash), (backup, backup_hash), (target, target_hash)):
        assert snapshot(database) == expected and file_hash(database) == digest
    print("Restore PASS: 10 matching rows, integrity_check ok, app operation passed, source and backup preserved")


def rollback(repo, revision, fallback, lab):
    current = lab / "current"
    prior = lab / "fallback"
    export_artifact(repo, revision, current)
    export_artifact(repo, fallback, prior)
    stores = {current: current / "quiz.db", prior: prior / "quiz.db"}
    run_worker("seed", current, stores[current], "grouped")
    run_worker("seed", prior, stores[prior], "classic")
    expected = {artifact: snapshot(store) for artifact, store in stores.items()}
    hashes = {artifact: file_hash(store) for artifact, store in stores.items()}
    assert expected[current] == expected[prior], "Lab schemas or synthetic rows differ"
    write_manifest(lab / "rollback-manifest.json", {
        "from": revision, "to": fallback, "return": revision,
        "stores": {artifact.name: str(store) for artifact, store in stores.items()},
        "snapshot": expected[current],
    })
    for stage, artifact, layout in (
        ("from", current, "grouped"), ("fallback", prior, "classic"), ("return", current, "grouped"),
    ):
        print(f"Rollback stage: {stage}", flush=True)
        run_worker("smoke", artifact, stores[artifact], layout)
        for directory, store in stores.items():
            assert snapshot(store) == expected[directory] and file_hash(store) == hashes[directory]
    print(f"Rollback PASS: {revision} -> {fallback} -> {revision}")


def main():
    if not __debug__:
        raise RuntimeError("Recovery checks require assertions enabled.")
    if sys.argv[1:2] == ["_worker"]:
        worker(*sys.argv[2:])
        return

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("procedure", choices=("restore", "rollback"))
    parser.add_argument("--revision", required=True, help="Full H4 or H5 artifact commit")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("--revision requires a full lowercase Git commit SHA")
    repo = Path(__file__).resolve().parents[2]
    lab = Path(tempfile.mkdtemp(prefix="MQ-H5-recovery-")).resolve()
    print(f"Recovery lab: {lab}", flush=True)
    if args.procedure == "restore":
        restore(repo, args.revision, lab)
    else:
        rollback(repo, args.revision, H3_SHA, lab)


if __name__ == "__main__":
    main()

"""Prepare, launch and verify two disposable H6 handover targets. Never retires them."""

import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

OLD_SHA = "815d5deca7b2ce060a785e1182d194771c9af6af"
PATCH_SHA = "1dff56e9ecac01dbeb31c819f8d81a7ac84bb30f"
OLD_HASH = "14cf6edf28d31cc00f5b8c4e41715567099a05c29fd011e350c2fbc6c0c0e3b6"
APP = "SoftwareProject2026/MillionaireQuiz_Folder"


def require(value, message):
    if not value:
        raise RuntimeError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], encoding="utf-8").strip()


def files(root):
    return {p.relative_to(root).as_posix(): digest(p) for p in sorted(root.rglob("*")) if p.is_file()}


def snapshot(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        return {
            "integrity": conn.execute("PRAGMA integrity_check").fetchone()[0],
            "schema": conn.execute("SELECT name,sql FROM sqlite_master WHERE type='table' ORDER BY name").fetchall(),
            "rows": conn.execute("SELECT * FROM questions ORDER BY id").fetchall(),
            "sequence": conn.execute("SELECT * FROM sqlite_sequence ORDER BY name").fetchall(),
            "user_version": conn.execute("PRAGMA user_version").fetchone()[0],
        }


def extract(archive, target, commit):
    with zipfile.ZipFile(archive) as source:
        require(source.comment.decode("ascii") == commit, "Wrong embedded archive commit")
        for item in source.infolist():
            name = PurePosixPath(item.filename)
            require(not name.is_absolute() and ".." not in name.parts
                    and "\\" not in item.filename and ":" not in item.filename
                    and ((item.external_attr >> 16) & 0o170000) != 0o120000,
                    "Unsafe ZIP member")
        source.extractall(target)


def load_lab(path):
    lab = path.resolve(strict=True)
    metadata = json.loads((lab / "handover.json").read_text(encoding="utf-8"))
    require(metadata["lab"] == str(lab), "Lab moved; prepare a new lab instead")
    for version, entry in metadata["targets"].items():
        require(version in ("OLD", "NEW")
                and Path(entry["root"]) == lab / ("MQ6-" + version)
                and Path(entry["database"]) == lab / "data" / (version + ".db"),
                "Unexpected target paths")
    return lab, metadata


def verify(lab, metadata, old_disabled=False):
    for name, archive in metadata["archives"].items():
        require(digest(lab / "archives" / name) == archive["sha256"], "Archive changed: " + name)
    for name, expected in metadata["data"].items():
        path = lab / "data" / name
        require(digest(path) == expected, "Synthetic data changed: " + name)
        actual = json.loads(json.dumps(snapshot(path)))
        require(actual == metadata["fixture"], "Synthetic schema/rows changed: " + name)
    for version, entry in metadata["targets"].items():
        root = Path(entry["root"])
        if version == "OLD" and old_disabled:
            require(not root.exists(), "Original OLD path is still available")
            root = lab / "OLD.disabled"
        require(root.is_dir() and files(root) == entry["files"], "Target files changed: " + version)
    require(git(Path(metadata["repo"]), "rev-parse", "v1.0^{commit}") == OLD_SHA, "Published tag changed")
    print("H6 handover check PASS: archives, sources, closed SQLite snapshots and v1.0 tag")
    if old_disabled:
        print("OLD original launch path absent; preserved OLD.disabled verified")
    return 0


def prepare(args):
    repo = args.repo.resolve(strict=True)
    require(git(repo, "rev-parse", "HEAD") == args.revision
            and not git(repo, "status", "--porcelain"), "Use a clean checkout of the agreed full SHA")
    require(git(repo, "rev-parse", "v1.0^{commit}") == OLD_SHA, "Wrong published v1.0 tag")
    subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", PATCH_SHA, args.revision], check=True)
    require(digest(args.old_zip) == OLD_HASH, "Wrong published v1.0 ZIP")
    protected = {n: digest(repo / APP / n) if (repo / APP / n).is_file() else None
                 for n in ("data/quiz.db", "local_data/quiz.db")}
    lab = Path(tempfile.mkdtemp(prefix="MQ-H6-handover-")).resolve()
    require(not lab.is_relative_to(repo) and not repo.is_relative_to(lab), "Lab overlaps checkout")
    (lab / "archives").mkdir()
    (lab / "data").mkdir()
    old_zip, new_zip = lab / "archives/v1.0.zip", lab / "archives/candidate.zip"
    shutil.copyfile(args.old_zip, old_zip)
    tracked = git(repo, "ls-tree", "-r", "--name-only", args.revision,
                  "--", ".github", "SoftwareProject2026").splitlines()
    packaged = [p for p in tracked if not {"__pycache__", "local_data"}.intersection(PurePosixPath(p).parts)
                and not p.endswith((".pyc", ".pyo"))]
    require(packaged, "No package inputs")
    subprocess.run(["git", "-C", str(repo), "archive", "--format=zip", "--output=" + str(new_zip),
                    args.revision, "--", *packaged], check=True)
    targets = {"OLD": lab / "MQ6-OLD", "NEW": lab / "MQ6-NEW"}
    extract(old_zip, targets["OLD"], OLD_SHA)
    extract(new_zip, targets["NEW"], args.revision)
    old_app, new_app = files(targets["OLD"] / APP), files(targets["NEW"] / APP)
    require(old_app == new_app, "Desktop application differs from published v1.0")
    for name in ("requirements.txt", "tests/gui_smoke.py", "tests/test_baseline.py",
                 "tests/h4_sqlite_compatibility.py", "tests/h5_recovery.py"):
        require(digest(targets["OLD"] / "SoftwareProject2026" / name)
                == digest(targets["NEW"] / "SoftwareProject2026" / name),
                "Dependency or retained-test drift: " + name)
    seed = lab / "data/seed.db"
    shutil.copyfile(targets["OLD"] / APP / "data/quiz.db", seed)
    with closing(sqlite3.connect(seed)) as conn, conn:
        conn.execute("DELETE FROM questions")
        conn.execute("UPDATE sqlite_sequence SET seq=47 WHERE name='questions'")
        for level, count in (("easy", 3), ("medium", 3), ("hard", 3), ("expert", 1)):
            for number in range(count):
                conn.execute("INSERT INTO questions(text,option_a,option_b,option_c,option_d,correct_index,level,category) "
                             "VALUES(?,?,?,?,?,?,?,?)",
                             (f"H6 comparison {level} {number}", "A", "B", "C", "D", 3, level, "Synthetic"))
    fixture = snapshot(seed)
    require(fixture["integrity"] == "ok" and [r[0] for r in fixture["rows"]] == list(range(48, 58)),
            "Unexpected synthetic fixture")
    metadata = {
        "lab": str(lab), "repo": str(repo), "candidate_sha": args.revision, "old_sha": OLD_SHA,
        "python": sys.version, "executable": sys.executable, "runner": args.runner,
        "fixture_id": "H6-SYNTHETIC-10", "fixture": fixture,
        "archives": {"v1.0.zip": {"sha256": OLD_HASH},
                     "candidate.zip": {"sha256": digest(new_zip)}},
        "data": {"seed.db": digest(seed)}, "targets": {},
        "scope": "Prepared targets; no independent handover or retirement claimed",
    }
    # Keep launchers inside their own code directories; all stores remain outside.
    quote = lambda value: "'" + str(value).replace("'", "''") + "'"
    for version, root in targets.items():
        store = lab / "data" / (version + ".db")
        backup = lab / "data" / (version + "-preserved.db")
        shutil.copyfile(seed, store)
        shutil.copyfile(store, backup)
        for path in (store, backup):
            metadata["data"][path.name] = digest(path)
        launcher = root / "Launch.ps1"
        launcher.write_text(
            "$ErrorActionPreference = 'Stop'\n& " + quote(sys.executable) + " -I -B "
            + quote(Path(__file__).resolve()) + " start --lab " + quote(lab)
            + " --target " + quote(version) + "\nexit $LASTEXITCODE\n", encoding="utf-8")
        metadata["targets"][version] = {
            "root": str(root), "database": str(store), "launcher": str(launcher), "files": files(root),
        }
    write_json(lab / "handover.json", metadata)
    after = {n: digest(repo / APP / n) if (repo / APP / n).is_file() else None for n in protected}
    require(after == protected, "Original project database changed")
    verify(lab, json.loads((lab / "handover.json").read_text(encoding="utf-8")))
    print("Lab:", lab)
    print("Candidate ZIP SHA-256:", metadata["archives"]["candidate.zip"]["sha256"])
    print("Fixture SHA-256:", metadata["data"]["seed.db"])
    print("OLD launcher:", metadata["targets"]["OLD"]["launcher"])
    print("NEW launcher:", metadata["targets"]["NEW"]["launcher"])
    print("Preserve this lab, archives and handover.json until sign-off.")
    return 0


BOOT = """
import os, sqlite3, sys
from pathlib import Path
root, store, version = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
assert Path(os.environ["MILLIONAIRE_DB_PATH"]) == store
sys.path.insert(0, str(root / "SoftwareProject2026/MillionaireQuiz_Folder"))
from data import db
assert Path(db.__file__).resolve() == root / "SoftwareProject2026/MillionaireQuiz_Folder/data/db.py"
assert db.DB_PATH.resolve() == store
print("PID:", os.getpid(), "adapter:", db.__file__, "database:", store, flush=True)
from app import App
app = App()
app.title("Millionaire Quiz | " + version)
app.geometry("760x550")
app.update_idletasks()
print("Runtime:", sys.version, "SQLite:", sqlite3.sqlite_version,
      "Tcl:", app.tk.call("info", "patchlevel"), "Tk:", app.tk.call("package", "provide", "Tk"),
      "client:", app.winfo_width(), app.winfo_height(), flush=True)
errors = []
def failed(kind, value, trace):
    import traceback
    errors.append(str(value))
    traceback.print_exception(kind, value, trace)
app.report_callback_exception = failed
app.mainloop()
assert not errors, errors
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    prep.add_argument("--repo", type=Path, required=True)
    prep.add_argument("--revision", required=True)
    prep.add_argument("--old-zip", type=Path, required=True)
    prep.add_argument("--runner", required=True)
    for name in ("start", "check"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--lab", type=Path, required=True)
        if name == "start":
            cmd.add_argument("--target", choices=("OLD", "NEW"), required=True)
        else:
            cmd.add_argument("--old-disabled", action="store_true")
    args = parser.parse_args()
    require(sys.version_info[:2] == (3, 14) and not sys.flags.optimize, "Use Python 3.14 without -O")
    if args.command == "prepare":
        return prepare(args)
    lab, metadata = load_lab(args.lab)
    if args.command == "check":
        return verify(lab, metadata, args.old_disabled)
    entry = metadata["targets"][args.target]
    root, store = Path(entry["root"]), Path(entry["database"])
    require(root.is_dir() and files(root) == entry["files"], "Requested target missing or changed")
    require(digest(store) == metadata["data"][store.name], "Requested synthetic store changed")
    started = datetime.now(timezone.utc)
    command = [sys.executable, "-I", "-B", "-c", BOOT, str(root), str(store), args.target]
    result = subprocess.run(command,
                            cwd=root / "SoftwareProject2026",
                            env={**os.environ, "MILLIONAIRE_DB_PATH": str(store), "PYTHONIOENCODING": "utf-8"},
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log_name = "launch-" + args.target + "-" + started.strftime("%Y%m%d-%H%M%S-%fZ")
    (lab / (log_name + ".log")).write_bytes(result.stdout)
    write_json(lab / (log_name + ".json"), {
        "target": args.target, "command": command, "cwd": str(root / "SoftwareProject2026"),
        "started_utc": started.isoformat(), "finished_utc": datetime.now(timezone.utc).isoformat(),
        "exit": result.returncode, "database_hash_after": digest(store), "log": log_name + ".log",
    })
    print(result.stdout.decode("utf-8", errors="replace"), end="")
    print("Launch receipt:", lab / (log_name + ".json"))
    require(result.returncode == 0, "Application launch failed")
    require(digest(store) == metadata["data"][store.name]
            and json.loads(json.dumps(snapshot(store))) == metadata["fixture"],
            "Gameplay changed its synthetic database")
    require(files(root) == entry["files"], "Launch changed target files")
    print(args.target + " launch PASS; SQLite unchanged; exit 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

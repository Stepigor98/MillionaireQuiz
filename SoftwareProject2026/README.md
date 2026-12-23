# Millionaire Quiz — H3 release notes

Millionaire Quiz is a desktop game built using **Python, Tkinter, and SQLite**.
[v0.2](https://github.com/Stepigor98/MillionaireQuiz/releases/tag/v0.2) was published at [`d75a1be`](https://github.com/Stepigor98/MillionaireQuiz/commit/d75a1be080acc51f697030d42e19ef9aaaa6b393). [CI](https://github.com/Stepigor98/MillionaireQuiz/actions/runs/49148733137) passed on that commit. See [release verification and feedback](docs/evidence/H3.md#published-release).

## Inherited from Part I

- Enter a player name and play 10 quiz questions (3 easy, 3 medium, 3 hard, 1 expert).
- Each question has four options and one correct answer.
- Win prizes for correct answers; take the money from €100 onward or lose on a wrong answer.
- Manage questions (add, edit, delete, search and filter by difficulty/category).
- View question counts by difficulty and category.

Part I also included a standalone 50/50 strategy and an optional Streamlit demo.

## H2 desktop feature

Use **50/50** once per game with a click or Tab and Space. Two wrong answers
are cleared and disabled. The correct answer and the first wrong answer in
input order keep their original positions and grading. Redrawing preserves
the hidden slots. The next question restores all four answers while the
button stays disabled as **50/50 used**. Play again or start a new game
from the menu to reset it. Invalid input or selection failure leaves an
unused lifeline available for retry. The session state stays in memory.

## H3 verification and limits

H3 adds regression tests and evidence. The application matches the H2
checkpoint. On the [reviewed revision](docs/evidence/H3.md), 16 unit tests
and three Tkinter smoke sections passed. New checks cover missing fields,
case-sensitive labels and whitespace, failed selection, original answer
positions, wrong-answer grading, post-game rejection and menu restart.
The repeat-use test detected removal of the availability check in isolation.

Windows CI runs the headless checks below. GUI smoke requires a display.
Check mouse and Tab/Space separately at 760 × 550. The deterministic choice
of survivor can make some positions predictable. The structural report
covers two modules and leaves three branch outcomes and the SQLite load
exception unverified. See [H3 evidence](docs/evidence/H3.md) for scope.

## Setup

Use CPython 3.14 with its standard-library `tkinter` and `sqlite3` modules.
The H3 setup check ran with 64-bit Python 3.14.10, Tkinter reporting Tcl/Tk
9.0/9.0, and SQLite 3.50.4. The Tcl/Tk values describe the reported
major/minor versions. A GUI run needs the Tcl/Tk runtime files and a
graphical session. On Linux, install the matching Tkinter OS package if
needed (for example, `python3-tk` for the system Python on Debian/Ubuntu).

The desktop application and checks require zero third-party Python packages.
From the Git checkout root in a fresh PowerShell session, use a temporary
environment. Keep this session open for the commands below. If the launcher
is unavailable, replace `py -3.14` with `python` after verifying version 3.14.

```powershell
Set-Location SoftwareProject2026
$venv = Join-Path $env:TEMP ('quiz-env-' + [guid]::NewGuid())
py -3.14 -B -m venv --without-pip $venv
if ($LASTEXITCODE -ne 0) { throw 'Environment setup failed' }
$env:Path = (Join-Path $venv 'Scripts') + ';' + $env:Path
python -B -c "import sys; assert sys.prefix != sys.base_prefix and sys.version_info[:2] == (3, 14); print(sys.executable)"
if ($LASTEXITCODE -ne 0) { throw 'Check the Python interpreter' }
python -B -c "import sys, sqlite3, tkinter; print(sys.version); print('Tcl/Tk', tkinter.TclVersion, tkinter.TkVersion); print('SQLite', sqlite3.sqlite_version)"
python -B -m tkinter
```

The Tk test command requires a display. Close the test window before
starting the game.

## Start with disposable data

Run from `SoftwareProject2026`. The app reads `MILLIONAIRE_DB_PATH` at
import. Set it before launching Python. This example uses a unique
absolute path with no credentials. First launch copies the bundled
47-question fixture to that path.

```powershell
$hadDbOverride = Test-Path Env:MILLIONAIRE_DB_PATH
$previousDbPath = $env:MILLIONAIRE_DB_PATH
$quizDir = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
$env:MILLIONAIRE_DB_PATH = Join-Path $quizDir 'quiz.db'
try {
    python -B MillionaireQuiz_Folder/main.py
    "START_EXIT=$LASTEXITCODE"
} finally {
    if ($hadDbOverride) {
        $env:MILLIONAIRE_DB_PATH = $previousDbPath
    } else {
        Remove-Item Env:MILLIONAIRE_DB_PATH
    }
    $quizDb = Join-Path $quizDir 'quiz.db'
    if (Test-Path -LiteralPath $quizDb) { Remove-Item -LiteralPath $quizDb }
    if (Test-Path -LiteralPath $quizDir) { [System.IO.Directory]::Delete($quizDir) }
}
```

Click **Start Game**, enter a test name and play. **Question Bank (Admin)**
and **Statistics** are also available. The tracked fixture is
`MillionaireQuiz_Folder/data/quiz.db`. The default runtime file
`MillionaireQuiz_Folder/local_data/quiz.db` is also tracked at the H1
checkpoint. Use the override to protect both files. The tests create their
own temporary copies and use synthetic CRUD rows.

## H3 checks

Run these headless checks from `SoftwareProject2026`. They match the
Windows CI checks. The compilation check writes no bytecode.

```powershell
@'
from pathlib import Path

for directory in ("MillionaireQuiz_Folder", "tests"):
    for source in sorted(Path(directory).rglob("*.py")):
        compile(source.read_bytes(), str(source), "exec")
print("Source compilation PASS")
'@ | python -B -
"COMPILE_EXIT=$LASTEXITCODE"

Push-Location MillionaireQuiz_Folder
try {
    python -B -c "from main import App; print(App.__name__)"
    "IMPORT_EXIT=$LASTEXITCODE"
} finally {
    Pop-Location
}

python -B -m unittest discover -s tests -v
"UNIT_EXIT=$LASTEXITCODE"
```

Expect compilation, import and the unit suite to exit 0. The database
tests cover fixture integrity, ordered question selection, CRUD,
repeat initialization, a missing difficulty and temporary-file cleanup.
The lifeline tests cover input validation, original slots, repeat use,
failed selection followed by retry, and the question and game lifecycle.

The separate GUI smoke needs working Tcl/Tk and an actual or virtual
display. It exercises game, admin and statistics paths on a temporary
database. It also calls the 50/50 controller and checks the existing
answer widgets through a question transition. From `SoftwareProject2026` run:

```powershell
python -B tests/gui_smoke.py
"GUI_EXIT=$LASTEXITCODE"
```

Expect `H3 Frontend smoke PASS`, `Frontend 50/50 UI smoke PASS` and
`GUI smoke PASS` with exit 0, including cleanup. Headless checks
cover compilation, import and unit behavior. GUI startup, widget behavior,
layout and keyboard interaction require a display. See
[H2 evidence and handoff](docs/evidence/H2.md) for recorded results.

## Optional 50/50 Streamlit demonstration

`requirements.txt` contains the separate demo's unpinned dependency.
From `SoftwareProject2026`, in a separate environment:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run MillionaireQuiz_Folder/ui/lifeline_demo.py
```

## GitHub and course requirements

The Git checkout preserves the inherited Part I history. See [H1 evidence](docs/evidence/H1.md) for the baseline and its review record.

For H1, record the original repository URL and baseline SHA, inherited features and existing issues, create one small scope/contract decision and obtain an independent human baseline check. Later stages H2–H6 use that evidence; do not claim they are complete now. The instructor must have access to issues, pull requests, reviews, check runs and releases, even if the repository is private.

Planning and historical documentation: `docs/` and `AGENTS.md`. Future roadmap items are proposals, not features already delivered.

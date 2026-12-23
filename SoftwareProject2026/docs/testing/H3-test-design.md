# H3 test design and baseline — desktop 50/50

## Revision and requirement sources

Application root: `SoftwareProject2026`. The [H1 evidence](../evidence/H1.md) identifies inherited Part I baseline `e0a6742aae4070e6f4a2c296bfa5aee1a4e3ac4b`. [H2 handoff](../evidence/H2.md) identifies accepted H1 start `69b32c13faad1239dfd4fa603b6bb0a2ef095183` and assessed H2 checkpoint `10c484a12682566060d8126935788e5b7f2f538e`. Both are ancestors of the confirmed H3 documentation base `ba4174f5a85595c41cd4fc1a262aa493ea869dd0` on `homework3`. The H2 checkpoint to H3 base diff changes only the H2 evidence index. The H1 assessed-checkpoint field remains a TODO in H1 evidence. The H1 start attribution comes from H2.

`H1-AC1` through `H1-AC8` refer to the unchanged numbered [H1 acceptance criteria](../requirements/feature_5050_lifeline.md). [ADR-001](../architecture/ADR-001-5050.md) supplies validation, lifecycle, service result and persistence details. Expected results below were recorded before executing the H2 suite. The README introduction describes the Part I desktop. At H2, Tkinter has the control and invokes the shared strategy through `GameScreen`. `App` owns session state and SQLite supplies question data.

## Classes and boundary

- Availability classes are available and already used in an active game. An inactive game or a stale question callback has no eligible activation.
- Valid data has exactly four strings whose trimmed labels are nonempty and pairwise distinct, with case-sensitive comparison. The correct index is an integer 0 through 3, excluding booleans. Use D (3) as the main fixture to expose accidental index compaction. A case-sensitive positive example is `[" A ", "a", "C", "D"]` with the original spaces preserved.
- Invalid representatives include missing fields, wrong label count or type, whitespace-only labels, trimmed duplicates and incorrect index type or range. Service exceptions and malformed service outputs are separate failure paths with valid question data.
- The boundary is the first successful activation, which changes availability from true to false and commits exactly two wrong hidden slots in the same callback. Compare the snapshot before that call, immediately after it and after one repeat. An error before success leaves the first-use opportunity intact.

| Active current question | Available | Valid input | Selection result | Expected |
| --- | --- | --- | --- | --- |
| No or stale | Any | Any | No call | Reject and preserve state |
| Yes | No | Any | No call | Preserve existing visibility and spent state |
| Yes | Yes | No | No call | Error feedback and preserve state |
| Yes | Yes | Yes | Exception or unusable result | Error feedback and preserve state. A later valid call can succeed |
| Yes | Yes | Yes | Two distinct original slots including correct, spent flag false, message string | Commit two wrong hidden slots and mark used |

## Traceability

In the fixture below, A/B/C/D are distinct labels, D is correct and W/X/Y/Z is the next question. Compare the displayed slots with a pre-call slot map. An eligible selection may keep any one wrong slot for the feature-level oracle. Check cardinality, membership, distinctness and original indices. The inherited strategy is deterministic by ADR and H2 asserts A/D for that implementation. A random selector would be checked with the invariants.

| H1 criterion | H3 test | Layer and path | Input and precondition | Expected result | Observable falsifier | H2 command or coverage |
| --- | --- | --- | --- | --- | --- | --- |
| AC1 | H3-01 | Tk start and App reset | Start a fresh game with a synthetic player | Four enabled original answers, 50/50 available and labelled 50/50 | Any initial disabled slot or used/disabled lifeline | G replay assertions and U lifecycle cover reset. M checks first entry |
| AC2 | H3-02 | Strategy, controller, Tk answer widgets | First activation on A/B/C/D, D correct | Exactly two wrong slots clear and disable. D and one wrong slot remain enabled in their original positions with their original grading callbacks | Hidden correct slot, wrong cardinality, moved label, callable hidden button, correct survivor fails to advance or wrong survivor advances | U strategy, success/repeat and lifecycle. G checks widgets and correct grading. Surviving wrong callback and widget position need targeted observation |
| AC3 | H3-03 | GameScreen activation and Tk control | Immediately repeat H3-02 with the same token | Spent control shows 50/50 used and is disabled. A direct repeat leaves state unchanged and does not invoke selection | Selection called again, availability restored or any hidden answer returns | U success/repeat and G controller smoke |
| AC4 | H3-04 | GameScreen render and progression | Redraw the used first question, then select D and advance | Same question and hidden slots survive redraw. Next question displays four enabled answers and 50/50 stays spent | Reload replaces question, hidden slot returns on redraw, or next question carries hidden slots or restores availability | U lifecycle and G controller smoke |
| AC5 | H3-05 | App reset, Start Game and ResultScreen | End a spent run and start through Play again. Repeat via Menu and Start Game | New run starts available with empty hidden set and fresh question selection. Previous callbacks cannot change it | Spent or hidden state leaks, old question set reused or old callback changes new run | U lifecycle and G replay. M adds menu route |
| AC6 | H3-06 | Controller validation and Tk feedback | Before first use, vary one invalid field in a renderable fixture where possible. Use trimmed duplicate labels for Tk | Invalid question rejected before selection. Feedback shown and prior visibility and availability preserved. Four answers stay enabled in the renderable unused fixture | Strategy called, feedback absent, any answer cleared or lifeline consumed | U invalid question, G duplicate labels and [U missing fields](../../tests/test_baseline.py#L179) |
| AC2, AC6, AC7 | H3-06a | Controller validation and question data | Active question and unused lifeline. Labels `[" A ", "a", "C", "D"]`, correct index 0 | Trimmed `A` and `a` are distinct and both are valid. Activation succeeds, spends the lifeline and keeps the correct original slot and one wrong slot. The stored labels remain exactly `[" A ", "a", "C", "D"]` | Validation rejects the fixture, selection is skipped, the lifeline stays available, the correct slot is hidden or the survivor count differs from two, or the stored label `" A "` loses either space | [U positive trim/case fixture](../../tests/test_baseline.py#L191) |
| AC6 | H3-07 | Strategy boundary, session and Tk feedback | Valid unused fixture, inject a selection exception or malformed output, then remove the injection | Feedback and identical pre-call game state on failure, followed by one successful retry | State changes on failure, feedback absent or a valid retry fails | [U failure and retry](../../tests/test_baseline.py#L210) and G exception/retry. U checks malformed results and mutation of the supplied slots |
| AC7 | H3-08 | Game progress and terminal controls | Snapshot current index, winnings and original question before activation. Exercise correct and wrong survivors on separate games. Cash out after three correct answers and attempt late activation after finish | Activation preserves snapshot. Correct survivor advances, wrong survivor loses, eligible cash-out remains EUR 100 and ended game rejects activation | Snapshot mutation, changed scoring, unexpected cash-out or post-end activation | U success/repeat and lifecycle, [U wrong survivor](../../tests/test_baseline.py#L273), [U post-finish guard](../../tests/test_baseline.py#L287) and G cash-out and general loss/win. The surviving wrong widget remains a targeted Frontend check |
| AC7, ADR SQLite | H3-09 | Session and SQLite integration | Capture disposable DB bytes after seeding synthetic question and before lifeline journey | No lifeline writes or schema changes. Original labels and correct index stay available in SQLite | Changed database bytes or persisted question fields | G byte comparison. U database fixture, CRUD and cleanup are supporting checks |
| AC8 | H3-10 | Desktop input and layout | At 760 × 550, use mouse in one new run and Tab/Space in another | Control and retained answers remain usable. Both inputs produce H3-02 and H3-03 | Clipped/unreachable control, missing focus activation or different state invariants by input | M required. G uses programmatic widget invocation |

U is the [headless suite](../../tests/test_baseline.py). G is the [Tkinter smoke](../../tests/gui_smoke.py), including its controller and general application sections. M is the manual desktop protocol below. Coverage describes the tests in source. Execution outcomes are recorded separately.

## H3 Backend verification

See [Backend regression and branch coverage evidence](H3-backend-coverage.md) for the updated unit suite, separate GUI smoke run, measured branches, and Frontend handoff. The H1 criteria and the expected results in the matrix remain the source of the checks.

## Reproduction

Run from the Git root in Windows PowerShell with CPython 3.14 and standard-library SQLite and Tkinter. For GUI and manual checks use a desktop session with working Tcl/Tk. The checkpoint must already exist locally. The export and runtime DB are disposable.

```powershell
$sha = '10c484a12682566060d8126935788e5b7f2f538e'
$fresh = Join-Path ([IO.Path]::GetTempPath()) ('millionaire-h3-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $fresh | Out-Null
$zip = Join-Path $fresh 'source.zip'
git archive --format=zip --output=$zip $sha
if ($LASTEXITCODE -ne 0) { throw 'The H2 checkpoint must exist locally.' }
Expand-Archive -LiteralPath $zip -DestinationPath $fresh
Set-Location -LiteralPath (Join-Path $fresh 'SoftwareProject2026')
py -3.14 -B -m venv --without-pip .venv
if ($LASTEXITCODE -ne 0) { throw 'Create the venv with a verified CPython 3.14 executable.' }
$python = (Resolve-Path '.venv/Scripts/python.exe').Path
"SHA=$sha"
$PSVersionTable.PSVersion
[Environment]::OSVersion.VersionString
& $python -B -c "import sys,sqlite3,tkinter; print(sys.version); print('Isolated:',sys.prefix!=sys.base_prefix); print('Tcl/Tk',tkinter.TclVersion,tkinter.TkVersion,'SQLite',sqlite3.sqlite_version)"
"ENV_EXIT=$LASTEXITCODE"
& $python -B -c "from pathlib import Path; files=[p for d in ('MillionaireQuiz_Folder','tests') for p in Path(d).rglob('*.py')]; [compile(p.read_bytes(), str(p), 'exec') for p in files]; print('Compiled',len(files),'sources')"
"BUILD_EXIT=$LASTEXITCODE"
Push-Location MillionaireQuiz_Folder
try {
    & $python -B -c "from main import App; print(App.__name__)"
    "IMPORT_EXIT=$LASTEXITCODE"
} finally {
    Pop-Location
}
& $python -B -m unittest discover -s tests -v
"UNIT_EXIT=$LASTEXITCODE"
& $python -B tests/gui_smoke.py
"GUI_EXIT=$LASTEXITCODE"
$manualDb = Join-Path $fresh 'manual-quiz.db'
& $python -B -c "import os,runpy,sys; os.environ['MILLIONAIRE_DB_PATH']=sys.argv[1]; sys.path.insert(0,'MillionaireQuiz_Folder'); runpy.run_path('MillionaireQuiz_Folder/main.py',run_name='__main__')" $manualDb
"APP_EXIT=$LASTEXITCODE"
```

If the launcher has no registered CPython 3.14, run `python --version` and substitute `python` for `py -3.14` on the venv line after verifying the version, or use the verified absolute executable path.

M. Start as `H3 Player`, shrink to the minimum window size and record the original four labels and slots. Use Tab to focus 50/50 and Space to activate. Record focus, the surviving slots, enabled states and the response to a second attempt. Choose a known correct survivor and record the four restored answers and spent lifeline on the next question. Answer until cash-out is enabled at EUR 100, cash out, and verify Play again restores availability. On a separate game use the mouse, observe equivalent slot and availability invariants, then return via Menu and Start Game to check reset. Record the known correct label from an independent answer key or a read-only query on the disposable SQLite copy. Log the actual question and slots observed because the game draws questions from the fixture. The H2 smoke supplies a known D-correct fixture and controlled error inputs for checks that require them.

## Draft Issue — Verify H3 desktop 50/50 against H1

- Use the H3 traceability matrix and preserve H1 acceptance criteria. Record the assessed H2 SHA and the H3 revision actually checked.
- Backend verification scope is H3-06 through H3-08. Check one missing-field case and H3-06a for the case-sensitive trimmed valid specimen, one existing failure/retry path, and the post-finish guard. Use controller fixtures and report the input, expected and actual state, selection call count where relevant, and exit status.
- Frontend verification scope is H3-02, H3-05 and H3-10. Verify real mouse and Tab/Space at 760 × 550, original positions and surviving wrong-answer grading, and restart via the menu. Use disposable data and report per-path observations.
- Tester reruns U and G at the export SHA and records environment, markers and exits, including any startup or cleanup failures. Architect reviews one teammate's bounded check against H1 and records the finding and disposition.
- Acceptance evidence includes expected and actual outcomes per assigned check, reproducible commands, and links to the revision, Issue, human contributions, reviews and run evidence where they exist. Record gaps and human release decisions explicitly.

## Original verification checklist

Record the person's name and role, their owned change and rationale, and a link to the contributed artifact. For a substantive review, identify the teammate's artifact and SHA, the H1 criterion or risk checked, the finding and its resolution or open disposition. For personal reproduction, record SHA, OS, PowerShell, Python, Tcl/Tk, SQLite, input and setup, exact command or interaction, expected and actual state, exit code if applicable, and transcript or screenshot link. For AI-assisted work, record the AI context, the action taken, the independent human check and the resulting human decision with rationale. Explain which layers and paths the evidence covers. The [H3 evidence index](../evidence/H3.md#individual-contributions-and-decisions) records the subsequent personal checks and decisions.

## Actual H3 baseline — Codex run

The run used a fresh export of `10c484a12682566060d8126935788e5b7f2f538e` with Windows NT 10.0.26300.0, PowerShell 5.1.26100.10068, CPython 3.14.10 AMD64 in a pip-free venv, Tcl/Tk 9.0/9.0 and SQLite 3.50.4. The Python launcher reported no registered interpreter. The verified `python` executable created the venv. See the reproduction block and the [H2 handoff](../evidence/H2.md) for commands and previous evidence.

| Check and input | Expected | Actual | Exit |
| --- | --- | --- | --- |
| Environment probe in exported app root | Isolated Python with importable Tkinter and SQLite | Isolated true and versions as above | 0 |
| Source build and entry-point import | Compile Python sources and import App | 19 sources compiled, App printed | 0 / 0 |
| U with synthetic strategy/controller fixtures and temporary copies of the 47-question fixture | Controller, strategy, database and cleanup assertions pass | 12 tests in 0.041 s, OK | 0 |
| G with the default Tcl/Tk library discovery | Both smoke sections and cleanup pass | App construction raised TclError for missing usable init.tcl before any GUI assertions | 1 |
| G with the bundled Tcl/Tk script archives extracted as below | Same expectations, including validation, retry, repeat, progression, replay, cash-out and unchanged SQLite | Both PASS markers printed and process completed successfully | 0 |

Both exported quiz.db files retained SHA-256 `2921aee73c9d627402add377418726a8c703846c2ca8581a328cbff4f6c7c75c` across the initial suite and GUI retry. The tests used their own temporary runtime files. The retry exercised programmatic Tk widget activation and the H2 assertions for A/B/C/D with D correct, trimmed duplicates and an injected exception. See the later [physical input and layout checks](#h3-frontend-functional-verification).

For the exact successful retry, use a separate PowerShell process or restore any prior environment overrides after running these commands. Run from the exported application root with the variables from the reproduction block. The commands resolve the base installation from the venv executable in `$python`. This also works when `python` on PATH is 3.11 and `py -3.14` created the venv with 3.14.10. The archive names match the bundled runtime observed in this run.

```powershell
$base = & $python -B -c "import sys; print(sys.base_prefix)"
if ($LASTEXITCODE -ne 0 -or -not $base) { throw 'Could not resolve the base Python installation from the venv.' }
$runtime = Join-Path $fresh 'tcl-runtime'
foreach ($name in 'libtcl9.0.4.zip','libtk9.0.4.zip') {
    Expand-Archive -LiteralPath (Join-Path $base "tcl/$name") -DestinationPath $runtime
}
$env:TCL_LIBRARY = Join-Path $runtime 'tcl_library'
$env:TK_LIBRARY = Join-Path $runtime 'tk_library'
$paths = Get-Item MillionaireQuiz_Folder/data/quiz.db,MillionaireQuiz_Folder/local_data/quiz.db
$before = $paths | Get-FileHash
& $python -B tests/gui_smoke.py
"GUI_RETRY_EXIT=$LASTEXITCODE"
"Exported DB differences=$(@(Compare-Object $before ($paths | Get-FileHash) -Property Path,Hash).Count)"
```

## Architect baseline reproduction in PowerShell

Pavels Semjonovs (Architect) supplied a terminal transcript from a fresh export of `10c484a12682566060d8126935788e5b7f2f538e`. The transcript is attached to the H3 conversation. The table below summarizes the transcript. No public copy is linked. The setup used Windows NT 10.0.26300.0, PowerShell 5.1.26100.10068 and `py -3.14 -B -m venv --without-pip .venv`. The probe confirmed isolated CPython 3.14.10 AMD64, Tcl/Tk 9.0/9.0 and SQLite 3.50.4. Commands and fixture inputs are listed under [Reproduction](#reproduction) and [Actual H3 baseline](#actual-h3-baseline--codex-run).

| Check | Expected | Observed in the personal transcript | Exit |
| --- | --- | --- | --- |
| Environment | Isolated venv with Tkinter and SQLite imports | Isolation and versions confirmed | 0 |
| Compilation and app import | All sources compile and App imports | 19 sources compiled and App printed | 0 / 0 |
| U on H2 strategy, controller and disposable SQLite fixtures | 12 tests complete successfully | 12 tests in 0.059 s, OK | 0 |
| G on the H2 Tkinter smoke fixtures | Both PASS markers and exit 0 | Both runs printed both PASS markers. The follow-up transcript captured the exit code | 0 on follow-up |
| Manual entry point with a unique manual-quiz-<GUID>.db override | Application launch command completes successfully | The follow-up transcript records clean process exit. Desktop observations are recorded below | 0 |

The initial export succeeded. A later attempt to run `git archive` again from inside the extracted application failed because the export has no Git metadata. The runner continued in the original export with its resolved venv. In a follow-up transcript the runner repeated the smoke command with immediate exit capture, then ran the manual launch command from the same export with a unique disposable database path.

Codex supplied the traceability matrix, pre-run expectations and reproduction commands. The runner independently executed the baseline commands and shared the terminal output. Codex transcribed the observed results above. The runner then reported the following desktop observations from the manual launch in the same H2 export. See [manual protocol M](#reproduction) for the launch command and expected interactions.

| H3 test | Expected | Personal observation |
| --- | --- | --- |
| H3-02 | Exactly two wrong slots are eliminated and the correct slot survives | The runner reported two eliminated options and that the correct answer remained. Exact slots, original positions and grading callbacks were not recorded |
| H3-05 | A new game allows a fresh activation and clears previous elimination state before use | The runner reported using 50/50 in a new game and observing that a different wrong option could be removed. The restart route and the four enabled slots before activation were not recorded |
| H3-10 | Mouse and Tab/Space both activate 50/50 at 760 x 550 | The runner reported that both input methods worked at 760 x 550 |

The runner also observed a surviving neighbor in the same row or column and an eliminated opposite corner in the questions they tried. [GameScreen](../../MillionaireQuiz_Folder/screens/game_screen.py) places A/B on the top row and C/D on the bottom row. The [strategy](../../MillionaireQuiz_Folder/lifelines/strategies.py) keeps the correct slot and the first wrong slot in input order. For A, B and C as the correct slot, the respective wrong survivors are B, A and A. For D as the correct slot, the survivor is A, so the two survivors are diagonal. The H2 smoke checks that D-correct example. H1 specifies original positions and two wrong eliminations, with no geometric constraint.

The question identity and answer-key method were not specified. Differences across games do not establish randomness for a fixed question. Repeat activation, next-question behavior and cash-out have automated smoke evidence from the personal run. This baseline transcript does not establish those manual interactions. See the [subsequent pre-release check](../evidence/H3.md#architects-personal-pre-release-check) and [release verification](../evidence/H3.md#published-release).

## H3 Frontend functional verification

Checked revision: `ec90b5900d31ce6f9132fb345c6e85c783816d2a` with the Frontend extension to `tests/gui_smoke.py` in the working tree.

Human runner: Arturs Vitols / FrostyPaw.

Environment: Windows PowerShell, Python 3.13.17, Tcl/Tk 8.6.15 and SQLite 3.50.4.

### Scope and results

The existing [GUI smoke](../../tests/gui_smoke.py) was extended to check widget positions, grading through the surviving wrong-answer button and restart through Menu / Start Game / Start. These checks cover real Tk widgets and callbacks that the headless controller tests do not create.

The following results update the existing H3 matrix without changing H1 expectations.

| Cases | Expected and observed |
| --- | --- |
| H3-02, H3-08 | With D correct, A and D remained in their original positions. Widget identity, grid coordinates and original question data were preserved. Selecting A produced Game over; selecting D advanced correctly. |
| H3-03, H3-04 | Repeat activation had no further effect. Redraw preserved hidden answers. The next question restored four answers while the lifeline remained used. |
| H3-01, H3-05 | Play again and Menu / Start Game / Start restored four enabled answers and an available lifeline. Automated and manual checks passed. |
| H3-06, H3-07 | Invalid labels and selection failure preserved state. The controlled manual failure left four answers and the lifeline available; retry succeeded. |
| H3-09 | The smoke's temporary SQLite byte comparison passed. Read-only checks also confirmed unchanged tracked database hashes. |
| H3-10 | Mouse and Tab/Space activation worked at 760 × 550. Controls and feedback remained visible. |

### Execution

From the repository root:

```powershell
py -B SoftwareProject2026/tests/gui_smoke.py
"H3_GUI_EXIT=$LASTEXITCODE"
```

Expected: all assertions pass and exit 0.
Actual: all three PASS messages printed, `H3_GUI_EXIT=0`.

The visible run used a temporary stdin launcher with ten synthetic A/B/C/D questions, D correct, player name `111` and one controlled first-attempt strategy failure. The runner confirmed all five manual steps: error/retry, disabled reuse, correct-answer progression, Menu restart, wrong-answer loss and Play again. The window closed without callback exceptions, `H3_MANUAL_EXIT=0`.

The [Backend review](https://github.com/Stepigor98/MillionaireQuiz/commit/ec90b5900d31ce6f9132fb345c6e85c783816d2a#commitcomment-214697287) records the separate personal run of 16 unit tests at the Backend revision, with exit 0.

### Assistance and limitations

Codex assisted with the creation of the test suite and prepared a provisional launch schedule. The tests were carried out by an operator, who also performed checks on the mouse and keyboard.

Branch coverage was not recalculated. This run used Python 3.13 rather than the documented 3.14. Fresh setup and full accessibility compliance are not established by these checks.

Proposed later user/proxy scenario: start a game, use 50/50, select a remaining answer, start a new game and report whether availability and feedback are understandable. No independent user/proxy feedback is claimed here.
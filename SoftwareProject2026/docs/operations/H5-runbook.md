# H5 desktop operations | Issue draft and rehearsal

## Issue draft — Verify desktop 50/50 and rehearse recovery

Preserve the [H1 criteria](../requirements/feature_5050_lifeline.md#acceptance-criteria) and [H4 improvement](../testing/H4-state-contract.md) through release and recovery. No feature or schema changes. Draft only.

1. Establish provenance, inspect configuration and reproduce the Windows checks below.
2. Require the journey objective, invalid-input rejection, desktop exploration and exact-candidate CI. Attach output, review links and human decision.
3. Before release, identify immutable H5 source and a compatible fallback. At the authorized H5 exercise, demonstrate rollback, return and independent fresh-target restore. Close only with versions, paths, before/after data checks, app outcomes and release evidence. Release publication and independent recovery on the final H5 candidate remain pending.

## Provenance and gate

Git root contains [Desktop checks](../../../.github/workflows/desktop-checks.yml). Run application commands from `SoftwareProject2026`, with [main.py](../../MillionaireQuiz_Folder/main.py) under `MillionaireQuiz_Folder`. Follow [README](../../README.md), [H2 setup](../evidence/H2.md) and [AGENTS](../../AGENTS.md).

**H4 handoff complete.** The [assessed checkpoint](https://github.com/Stepigor98/MillionaireQuiz/commit/ce2a8cd9e6b45f1dcfc8787aaa8d8a49f4f0aae2) descends from [H1](../evidence/H1.md) 69b32c1, [H2](../evidence/H2.md) 10c484a, [H3](../evidence/H3.md) d75a1be and H4 frontend ae3fe57. The [Architect Accepted Review](https://github.com/Stepigor98/MillionaireQuiz/commit/ce2a8cd9e6b45f1dcfc8787aaa8d8a49f4f0aae2#commitcomment-215637009), [Final Tester Review](https://github.com/Stepigor98/MillionaireQuiz/commit/ce2a8cd9e6b45f1dcfc8787aaa8d8a49f4f0aae2#commitcomment-215660994) and [successful CI](https://github.com/Stepigor98/MillionaireQuiz/actions/runs/49884958506) close the SQLite finding. See [final verification](../evidence/H4.md#final-verification) for scope and limits.

**H5 baseline.** [41baa15e758fb483eb9ad67ff9051b9fae1252b3](https://github.com/Stepigor98/MillionaireQuiz/commit/41baa15e758fb483eb9ad67ff9051b9fae1252b3) adds only H4.md evidence to ce2a8cd. [Baseline CI](https://github.com/Stepigor98/MillionaireQuiz/actions/runs/49899369380) passed on homework4. For release, supply the agreed H5 candidate SHA at runtime, repeat verification on its export and require successful CI for that candidate, personal desktop evidence and a human release decision.

**Fallback.** GitHub release and tag metadata confirm [v0.2 — H3 Early Release](https://github.com/Stepigor98/MillionaireQuiz/releases/tag/v0.2) and tag v0.1.0 both point to d75a1be080acc51f697030d42e19ef9aaaa6b393. Only v0.1.0 was present locally. Export the full pinned H3 SHA below. H2 and H3 application trees match.

Manual review of `git diff v0.1.0 HEAD` at this start found unchanged [requirements](../../requirements.txt) (unpinned optional Streamlit demo, excluded). Desktop uses stdlib. Windows CI retains checkout@v4, setup-python@v5, Python 3.14 and contents read. Full history now supplies the historical object and CI adds the compatibility runner. Moving major refs, windows-latest and patch versions limit reproducibility. No dependency scanner or advisory coverage claimed. At H5 planning, only [GameScreen](../../MillionaireQuiz_Folder/screens/game_screen.py) had changed in production since H3, grouping and styling the control and feedback. Adapter, strategy and schema code stayed identical.

## One executable journey and objective

Run [gui_smoke.py](../../tests/gui_smoke.py), especially `exercise_lifeline_controller`. Preselected completion rate = 100 × successful processes / 5 percent. Require 5/5, each exit 0 with all four PASS prefixes below, no retries. Five fresh processes exercise repeated startup and session reset within a short desktop check. This small sample gives no population reliability estimate.

- AC1–5,7. Start with four enabled slots. The patched question fetch fixes A/B/C/D with correct index 3. Activate once, keep A and D in place, blank and disable B/C. Repeat and redraw preserve state, score and progress. D advances with four choices and spent control. Losing and replay restore availability. Three correct answers allow EUR 100 cash-out. Gameplay preserves database bytes.
- AC6 trust boundary. Question Bank or old SQLite content reaches `activate_5050` as an untrusted question. Protect session availability, hidden indices and progress. Require four nonblank strings distinct after case-sensitive trimming and an exact integer 0–3. Inject A/" A "/C/D at the controller. Expect "Invalid question data.", no strategy call, four active choices and unused lifeline. Valid input permits retry. This guard covers activation only. It cannot guarantee safe rendering of arbitrary rows or restrict filesystem access.
- AC8 and H4. At 760 × 550 check mapped, unclipped button and feedback beneath it for available, invalid, retry and used states. Widget invocation leaves physical input and readability for a person.

## Personal reproduction

From Git root in Windows PowerShell with Python 3.14, Git and an interactive desktop, run the entire block. Use a new lab each time. The archive includes the committed sample for first-launch tests and excludes local_data. Tests manage disposable targets. Stop on any missing prerequisite, wrong source/path, unexpected write or failed gate. Inspect individual exit lines even if the shell succeeds.

Paste the block below, then run `. $checks -ReviewSha (Read-Host 'Full agreed review SHA')`. Enter the 40-character commit ID from the review request independently of local HEAD. The leading dot keeps the lab variables and export function available for the next steps. The H4 baseline is an ancestry check only.

```powershell
$checks = {
param([Parameter(Mandatory)][ValidatePattern('^[0-9a-fA-F]{40}$')][string]$ReviewSha)
$ErrorActionPreference = 'Stop'
$repo = (git rev-parse --show-toplevel)
$h4 = '41baa15e758fb483eb9ad67ff9051b9fae1252b3'
$h3 = 'd75a1be080acc51f697030d42e19ef9aaaa6b393'
if ((git branch --show-current) -cne 'homework5' -or (git rev-parse HEAD) -ne $ReviewSha) { throw 'Wrong source' }
git merge-base --is-ancestor $h4 $ReviewSha
if ($LASTEXITCODE) { throw 'Cannot verify H4 ancestry' }
git merge-base --is-ancestor $h3 $h4
if ($LASTEXITCODE) { throw 'Cannot verify H3 ancestry' }
"Source PASS: homework5 $ReviewSha (H4 base $h4)"
$lab = Join-Path ([IO.Path]::GetTempPath()) "MQ-H5-$([guid]::NewGuid())"
New-Item -ItemType Directory -Path $lab | Select-Object FullName
function Export-QuizSource($rev,$name) {
    $zip = Join-Path $lab "$name.zip"
    git -C $repo archive --format=zip --output=$zip $rev -- ':(glob)SoftwareProject2026/**/*.py' SoftwareProject2026/MillionaireQuiz_Folder/data/quiz.db
    if ($LASTEXITCODE) { throw 'Archive failed' }
    Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $lab $name)
}
Export-QuizSource $ReviewSha H5
python -I -B -m venv --without-pip "$lab\venv"
if ($LASTEXITCODE) { throw 'venv failed' }
$py = "$lab\venv\Scripts\python.exe"
$PSVersionTable.PSVersion.ToString()
Push-Location "$lab\H5\SoftwareProject2026"
try {
    & $py -I -B -c "import platform,sys,sqlite3,tkinter as t,pathlib; print(platform.platform(),sys.version,t.TclVersion,t.TkVersion,sqlite3.sqlite_version); assert sys.version_info[:2]==(3,14) and sys.prefix!=sys.base_prefix; files=list(pathlib.Path('.').rglob('*.py')); print(len(files)); [compile(f.read_bytes(),str(f),'exec') for f in files]; sys.path.insert(0,'MillionaireQuiz_Folder'); from main import App; print(App.__name__)"
    if ($LASTEXITCODE) { throw 'Preflight failed' }
    & $py -I -B -m unittest discover -s tests -v
    "unit exit $LASTEXITCODE"
    & $py -I -B tests/h4_sqlite_compatibility.py $repo
    "compat exit $LASTEXITCODE"
    foreach ($i in 1..5) {
        & $py -I -B tests/gui_smoke.py
        "GUI $i exit $LASTEXITCODE"
    }
} finally { Pop-Location }
}
```

**Codex observations only.** Windows 11 build 26300, PowerShell 5.1.26100.10248, CPython 3.14.10 AMD64, Tcl/Tk 9.0, SQLite 3.50.4. Lab MQ-H5-eb1f3026-d782-43d1-baf1-cf136e430af7. At ce2a8cd all expectations below matched.

| Check | Expected and observed | Exit |
| --- | --- | --- |
| Preflight and [unit tests](../../tests/test_baseline.py) | 20 files compiled, App imported, 20/20 passed including stale activation and bounded sequences | 0 each |
| [Historical runner](../../tests/h4_sqlite_compatibility.py) | H3 paths matched, 10 synthetic rows in 3/3/3/1 order, missing expert rejected on nine-row copy, schema/rows/bytes preserved across reads, cleanup passed | 0 |
| Journey | H4 layout smoke PASS, H3 Frontend smoke PASS, Frontend 50/50 UI smoke PASS, GUI smoke PASS in 5/5 (100%) | 0,0,0,0,0 |

**Codex rerun on 41baa15.** The same environment and objective applied in fresh lab MQ-H5-99d5a7ad-a027-4a65-a68b-3f354c0c7058. All results in the table matched again, including 20 tests in 0.100 s, both SQLite cases and four markers in each of five GUI processes. Every command exited 0.

## One exploratory check | focus after restart

After passing the block, use the same shell. This launcher creates a fresh synthetic database with D correct throughout. Use only a new filename in the lab.

```powershell
$launch = @'
import os, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve(strict=True)
target = root / "personal.db"
os.environ["MILLIONAIRE_DB_PATH"] = str(target)
sys.path.insert(0, str(root / "H5/SoftwareProject2026/MillionaireQuiz_Folder"))
from data import db
assert db.DB_PATH == target
target.touch(exist_ok=False)
db.init_db()
for q in db.list_questions():
    db.delete_question(q["id"])
for level,n in zip(("easy","medium","hard","expert"),(3,3,3,1)):
    for i in range(n):
        db.add_question(f"Demo {level} {i}",list("ABCD"),3,level,"Synthetic")
assert db.total_questions() == 10
from main import App
app = App()
app.geometry("760x550")
app.mainloop()
'@
$launch | & $py -I -B - $lab
"personal exit $LASTEXITCODE"
```

Timebox two minutes. Start Game → enter Demo → Start. Click 50/50, try again, then D. Check A/D, spent state and next question as above. Menu → Start Game → Demo → Start. Tab to 50/50, check visible focus, press Space twice. Expect the same single elimination, readable grouped status and no unintended answer or score change. Close normally (expected exit 0). Record scaling, focus, text, survivors and actual exit. Stop and capture divergence.

## Recovery plan for the release candidate

1. Use a separate fresh MQ-H5 lab and verified H5 export. Run `Export-QuizSource $h3 H3` from the setup above. Record both Git SHAs, archive SHA-256 via Get-FileHash, interpreter versions and resolved adapter paths. Before each import set MILLIONAIRE_DB_PATH in a fresh child process to an absolute, dedicated lab file. Assert db.DB_PATH matches. Never open runtime data, reuse a destination or start on an absent restore target.
2. Create a nonempty synthetic source as in the launcher. Close writers. Before app initialization capture read-only SQLite integrity_check (ok), user_version, sqlite_master DDL, table_info(questions), sqlite_sequence and every ordered row including IDs. Require 10 unique IDs, easy/medium/hard/expert counts 3/3/3/1, A–D, index 3 and Synthetic. Compare against each version's independently initialized synthetic schema. Empty targets can silently seed. Stop on drift or unknown compatibility. For incompatible schemas isolate a separately validated H3 store and retain H5 data for return.
3. **Code rollback.** On isolated compatible copies run H5 → H3 → same H5 in separate processes, closing each before changing source. Use each export's main.py with its assigned copy. Check actual imported version/path, ten playable questions, single 50/50, D advances and replay resets after loss. Expect H3 styling during fallback and grouped H4 feedback on return. Compare snapshots after each run. Code rollback cannot repair data.
4. **Separate restore.** From a new closed synthetic H5 source use sqlite3.Connection.backup to an exclusively created backup, close and verify it. Reopen backup read-only and use backup again into a different exclusively created restore file. Compare both to the source snapshot before launch. Run H5 against restore only, repeat app checks and compare all snapshots again. Preserve source and backup. On any mismatch, lock, bad integrity, wrong version or nonzero exit stop, retain evidence and withhold release.

## Backend trust and recovery commands

Run these commands from `SoftwareProject2026` on Windows with Python 3.14
and a desktop session. The trust check reuses the historical runner's disposable
H4 fixture. A legacy SQLite row containing `["A", " A ", "C", "D"]` with
correct index 3 is loaded through the real adapter. The controller rejects it
before selection, preserves the question, progress, winnings, availability
and hidden slots, and leaves the SQLite snapshot and bytes intact. A deliberate
correction of the disposable row permits a retry on the same token. The correct
D and the wrong A survive in their original slots. This control covers
lifeline activation on stored questions.

```powershell
$repo = git rev-parse --show-toplevel
git rev-parse HEAD
py -3.14 -I -B tests/h4_sqlite_compatibility.py $repo
if ($LASTEXITCODE -ne 0) { throw 'Compatibility or trust check failed' }
```

Expect exit 0, the historical compatibility markers, `H5 trust PASS` and
fixture cleanup. The disposable fixture is created by the H3 release adapter
and copied before any test modifications.

For release rehearsal, use the full, agreed H5 release candidate SHA. For
the Backend preview, the accepted H4 checkpoint is
`ce2a8cd9e6b45f1dcfc8787aaa8d8a49f4f0aae2`. The fallback is H3 tag
`v0.2`, pinned to `d75a1be080acc51f697030d42e19ef9aaaa6b393`.

```powershell
$candidate = Read-Host 'Full agreed SHA for this restore run'
py -3.14 -I -B tests/h5_recovery.py restore --revision $candidate
if ($LASTEXITCODE -ne 0) { throw 'Fresh-target restore failed' }
```

The runner creates a new named lab in the system temporary directory. It
writes `source-manifest.json` before backup with the artifact and source
hashes, ordered IDs and rows, difficulty counts, SQLite version, schema,
integrity result and sequence. It uses SQLite backup to create
`backup/backup.db` and then to restore the read-only backup into the
previously absent `restored/target.db`. Expect `Backup PASS`, an app smoke
from the restored database and `Restore PASS`. Check the manifest against the
output. Keep the synthetic source and backup in the lab for the duration of
the review. The runner compares all three snapshots and their file hashes
after the app closes.

```powershell
$candidate = Read-Host 'Full agreed SHA for this rollback run'
py -3.14 -I -B tests/h5_recovery.py rollback --revision $candidate
if ($LASTEXITCODE -ne 0) { throw 'Rollback or return failed' }
```

This command exports two source ZIPs and checks each embedded commit ID,
archive and requirements hash, and extracted files. Each artifact has an
independently seeded store and a recorded Python/SQLite version. The runner
checks schema and sample records before the first launch, then opens and
closes the current version, the classic H3 version and the same current
version in separate processes. Expect grouped, classic, grouped controls
and three app smoke results, followed by `Rollback PASS`. Before import
every process binds its own `MILLIONAIRE_DB_PATH` and checks the imported
adapter and SQLite pathname. Inspect `artifact.json` and
`rollback-manifest.json` for the from/to/return commits and lab paths.
Stop on a nonzero exit, invalid path, incompatible schema, integrity failure,
or changed store. The smoke invokes real Tk widgets programmatically.
Physical input and the independent release checks are recorded by Tester.

### Backend rehearsal results

Windows 11 build 26300, CPython 3.14.10, Tcl/Tk 9.0, SQLite 3.50.4.
The test tools were exercised on the Backend working diff based on `a22048c`.

| Check | Expected and observed | Exit |
| --- | --- | --- |
| H3/H4 suite and stored-question trust check | 20 unit tests and four GUI smoke markers. Historical 10-row input passed, a missing expert question was rejected, and an invalid stored label was rejected before a successful corrected retry. Game state and SQLite snapshots matched the assertions. | 0 each |
| Restore of the `a22048c` application export | Ten rows with IDs 48–57 matched the source manifest. Integrity check returned `ok`. The restored database supported 50/50, progression and replay. The source and backup hashes matched before and after the restore. | 0 |
| Existing restore target | The target was rejected with `FileExistsError`. The original target bytes were preserved. | 0 for the assertion |
| Rollback preview | `ce2a8cd → d75a1be → ce2a8cd`. The three application processes exercised grouped, classic and grouped controls. Both SQLite stores matched their recorded snapshots after all stages. | 0 |

The restore backup SHA-256 was
`9f6c7721b0ed08937888afa2ea676fc3e6f94b84fad97392b7f6f41d33b39673`.
These are Backend rehearsal results. Tester repeats both recovery procedures
independently against the final H5 release candidate.

## Architect's personal reproduction

Source: user-supplied PowerShell transcript, no public transcript link supplied. The architect confirmed the [original SHA](https://github.com/Stepigor98/MillionaireQuiz/commit/ce2a8cd9e6b45f1dcfc8787aaa8d8a49f4f0aae2) on homework5 and independently ran the original blocks pinned to ce2a8cd in MQ-H5-cf276c7f-7fe9-4801-b39e-ee46d72ae57a. Windows 11 build 26300, PowerShell 5.1.26100.10248, CPython 3.14.10 x64, Tcl/Tk 9.0, SQLite 3.50.4.

| Expected | Personal result |
| --- | --- |
| Compile and import, 20 tests pass | 20 files, App, preflight guard passed. 20/20 in 0.097 s, unit exit 0 |
| H3 adapter identity and unchanged snapshots | Expected and imported paths matched. Ten rows passed, nine without expert rejected. Schema, rows and bytes preserved across reads, cleanup passed, exit 0 |
| Five complete journeys | All four markers each time, exits 0/0/0/0/0, 100% objective met |
| Synthetic desktop opens and exits cleanly | Ten-row assertion passed, 760 × 550 requested, personal exit 0. Physical input, actual window size and readability await observations |

**AI use and decision.** The architect requested isolated H5 checks and confirmed the baseline. Codex prepared the runbook and ran a separate lab. The architect reproduced the automated results above. Acceptance of the recovery plan and release remains pending.

### Review scope

The [accepted H4 review](https://github.com/Stepigor98/MillionaireQuiz/commit/ce2a8cd9e6b45f1dcfc8787aaa8d8a49f4f0aae2#commitcomment-215637009) covers the adapter identity fix. The architect observed identical paths. Codex separately probed the guard with a hard-link alias and a distinct file. The alias reached the write boundary and the distinct file was rejected before creation. For H5, record a separate review of another contributor's H5 work with its diff, risk, independent check and decision when available.

## Frontend verification and release inputs

Runner: Arturs Vitols / FrostyPaw, 17 December 2026. Windows 11 build 26300, Python 3.13.17, Tcl/Tk 8.6.15, SQLite 3.50.4; 760 × 550, scaling 1.3333. Release target: Python 3.14.

Base: `e7a080f11adb40192c08e9679822744dfa14ebac` plus the focus fix. The [Accepted Backend Review](https://github.com/Stepigor98/MillionaireQuiz/commit/e7a080f11adb40192c08e9679822744dfa14ebac#commitcomment-215825930) records the personal trust/restore/rollback reproduction before this fix; Tester repeats recovery on the final candidate.

Journey: `python -I -B tests/gui_smoke.py`, temporary SQLite and synthetic A/B/C/D with D correct. The objective remains five fresh processes, no retries, 100% completion; each requires exit 0 and the four retained PASS prefixes.

| Check | Expected and observed | Exit |
| --- | --- | --- |
| Initial five-process run on clean `e7a080f` | 5/5, 100%; all retained prefixes; no stderr. | 0/0/0/0/0 |
| Exploration: 94.66 s of planned 120 s; follow-ups 43.53 s | Lifeline behavior passed, but the operator counted 37 Tab presses before visible answer focus. | 0 on initial closure |
| Codex regression check in isolated exports | New assertion failed with `Tab reached a covered screen` on old code and passed after the fix. | 1 before / 0 after |
| Post-fix personal unit suite | `python -I -B -m unittest discover -s tests -v`: all 20 passed. | 0 |
| Post-fix personal indicator | 5/5, 100%; no retries or stderr; retained prefixes and H5 focus marker in every run. | 0/0/0/0/0 |
| Post-fix physical recheck, 33.58 s | First Tab reached A, Space activated 50/50 once, and Menu restart preserved usable navigation. No callback errors. | 0 |

The inherited `App.show` kept covered pages mapped. The five-line fix unmaps inactive pages and restores the selected page. GUI regression checks Tab/Shift+Tab, disabled slots and restart; controller mocks gained the Tk methods without changing their state assertions.

Local receipts retain both versions, source hashes and logs. Fixed run `20261217-191744-6d73de44` and manual run `manual-20261217-191834-b0ab8782` identify working diff SHA-256 `ce96da9388c4d0a2cd22e5ab2c6df888551cca1eb8d841e4bc2afda9d39342ff`. Sources, both protected databases and temporary gameplay data stayed unchanged during their checks.

Codex prepared the patch and checks. Arturs applied it, reran the commands, verified physical input and retained the small fix. The exploration exposed a gap in the otherwise passing journey. This local sample does not establish an SLA, load capacity, fresh Python 3.14 setup or full accessibility.

### Desktop operation and artifact identity

Follow [README setup](../../README.md#setup) and [disposable start](../../README.md#start-with-disposable-data). Bind an absolute new `MILLIONAIRE_DB_PATH` before import; start `MillionaireQuiz_Folder/main.py`. Stop with Exit or window close, require exit 0, and close writers before backup. Use the checks above; unexpected errors or writes stop release.

After committing all release inputs, run from the Git root with the agreed candidate SHA:

```powershell
$releaseSha = (Read-Host 'Full agreed H5 candidate SHA').Trim().ToLowerInvariant()
if ($releaseSha -notmatch '^[0-9a-f]{40}$' -or (git branch --show-current) -ne 'homework5' -or (git rev-parse HEAD) -ne $releaseSha) { throw 'Wrong candidate' }
if (git status --porcelain) { throw 'Candidate checkout must be clean' }
$packageDir = Join-Path ([IO.Path]::GetTempPath()) ('MQ-H5-release-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $packageDir | Out-Null
$releaseZip = Join-Path $packageDir 'MillionaireQuiz-H5.zip'
git archive --format=zip --output=$releaseZip $releaseSha -- SoftwareProject2026 .github ':(exclude)SoftwareProject2026/MillionaireQuiz_Folder/local_data/**' ':(exclude,glob)SoftwareProject2026/**/__pycache__/**'
if ($LASTEXITCODE) { throw 'Artifact export failed' }
python -I -B -c "import sys,zipfile; archive=zipfile.ZipFile(sys.argv[1]); assert archive.comment.decode('ascii')==sys.argv[2]; print('Artifact identity PASS:',sys.argv[2])" $releaseZip $releaseSha
if ($LASTEXITCODE) { throw 'Artifact identity failed' }
Get-FileHash -LiteralPath $releaseZip -Algorithm SHA256
Expand-Archive -LiteralPath $releaseZip -DestinationPath (Join-Path $packageDir 'unpacked')
```

Record SHA, ZIP hash and runtime versions; follow README from `unpacked/SoftwareProject2026` with new disposable data. The ZIP includes the fixture, README, tests, CI and runbook, excluding local_data and bytecode. Schema, dependencies and configuration are unchanged; optional Streamlit is excluded. H3 fallback lacks the focus fix.

Require **exact-candidate CI success**, GUI/focus and personal desktop checks, plus independent rollback/return and fresh restore. [H3 sensitivity](../evidence/H3.md#personal-sensitivity-reproduction) recorded clean 0 / isolated mutant 1 / clean repeat 0: a failed check blocks release. No new bad PR was created. Later stages complete H5 issue/PR-or-agreed-review links, readiness and actual tag/release URLs; publication is pending.

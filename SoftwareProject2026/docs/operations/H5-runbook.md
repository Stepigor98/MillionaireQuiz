# Desktop operations | H5 history and H6 handover

## H6 handover — proposed v1.1

[v1.0](https://github.com/Stepigor98/MillionaireQuiz/releases/tag/v1.0) is the published previous version at `815d5deca7b2ce060a785e1182d194771c9af6af`. The H6 candidate includes the [Issue #8](https://github.com/Stepigor98/MillionaireQuiz/issues/8) patch `1dff56e9ecac01dbeb31c819f8d81a7ac84bb30f`: checkout v7.0.1 and setup-python v7.1.0 declare Node.js 24. Windows, Python 3.14, read-only permissions, full history and existing CI steps stay unchanged. [Independent handover and retirement](../evidence/H6.md#tester--independent-handover-and-retirement) were accepted for the disposable lab. Publication remains pending. The H5 sections below are historical records.

### Frontend verification

Runner: Arturs Vitols / FrostyPaw, 18 December 2026. Windows 11 build 26300, CPython 3.14.11 x64, actual Tcl/Tk 9.0.5, SQLite 3.50.4, client 760 × 550, scaling 1.3333. The [Accepted Backend Review](https://github.com/Stepigor98/MillionaireQuiz/commit/1dff56e9ecac01dbeb31c819f8d81a7ac84bb30f#commitcomment-216076293) records the configuration check and three rejected temporary configurations (expected exit 1).

Published v1.0 ZIP SHA-256: `14cf6edf28d31cc00f5b8c4e41715567099a05c29fd011e350c2fbc6c0c0e3b6`. Its ZIP comment identifies the release commit. The H6 export uses the same exclusions: local_data and Python bytecode. Application files, sample DB, requirements and retained tests matched byte for byte.

| Personal check | Expected and observed | Exit |
| --- | --- | --- |
| Both version exports | Compile/import, 20 unit tests and historical SQLite compatibility passed for each version. The ten-row read and rejected nine-row read preserved storage; stored duplicate rejected, corrected retry accepted. | 0 each |
| H5 journey indicator | 5/5 fresh GUI processes per version, no retries, 100%; the four retained markers plus H5 focus appeared in every process. H4 layout/error/retry checks passed. | 0 each |
| Same-input comparison | H6-SYNTHETIC-10, IDs 48–57, easy/medium/hard/expert counts 3/3/3/1, A/B/C/D, key D. Production fetch returned all records; the paired UI journey fixed their order. Original slots, repeat prevention, progression, replay and EUR 100 results matched. | 0 |
| Physical mouse/keyboard | Operator confirmed all five steps for OLD and the NEW repeat: first Tab to A, both traversal directions, Space and mouse activation, blocked reuse, next question, Menu/replay reset, EUR 100 and visible feedback. No callback errors; both stores unchanged. | 0 each |

Both synthetic stores retained SHA-256 `52ec10d785406cc57f823c1fe30015742602440be9dcf6b98ca014fcd4ff2978`, identical ordered rows, schema and integrity_check ok. Both original checkout DB hashes and the published ZIP stayed unchanged. Retained receipt IDs: comparison `desktop-20261218-194949Z-5f40f4ed`; OLD physical `manual-20261218-195355Z-b149d868`; NEW physical repeat `manual-20261218-195724Z-a27d828b`. The earlier NEW closure is superseded by the repeat.

Codex prepared the helpers and retrieved CI evidence; Arturs ran the commands and supplied the physical observations. Arturs accepts preserving the existing desktop behavior and proceeding to independent Tester handover. [Backend CI attempt 1](https://github.com/Stepigor98/MillionaireQuiz/actions/runs/50366720128) succeeded on 1dff56e: runner 2.338.2, Python 3.14.11, required steps successful, complete log including setup/post had zero Node.js 20 matches, annotations empty. Resolved action SHAs: checkout `3d3c42e5aac5ba805825da76410c181273ba90b1`, setup-python `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`. Require a fresh exact-SHA CI result after committing handover inputs.

### Clean checkout, setup and artifact

Use your own GitHub account. The repository owner Stepigor98 grants access when needed; verify that [repository](https://github.com/Stepigor98/MillionaireQuiz), [Actions](https://github.com/Stepigor98/MillionaireQuiz/actions) and [Releases](https://github.com/Stepigor98/MillionaireQuiz/releases) are readable. Route maintenance requests through Issue #8: Architect PavelsSemjonovs coordinates scope, C0mply owns the CI change, FrostyPaw supplies desktop instructions, and Stepigor98 performs independent Tester checks. Do not copy credentials into the handoff.

Tester performs the following Git commands manually in a new directory. Keep full history for the historical fixture. Enter the agreed full H6 candidate SHA supplied by Frontend.

```powershell
git clone --branch homework6 https://github.com/Stepigor98/MillionaireQuiz.git MillionaireQuiz-H6-check
if ($LASTEXITCODE) { throw 'Clone failed' }
Set-Location MillionaireQuiz-H6-check
$h6Sha = (Read-Host 'Full agreed H6 candidate SHA').Trim()
git switch --detach $h6Sha
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $h6Sha -or (git status --porcelain)) { throw 'Wrong or dirty candidate' }
$h6Repo = (Get-Location).Path
$h6Env = Join-Path $env:TEMP ('MQ-H6-env-' + [guid]::NewGuid())
pymanager exec -3.14 -I -B -m venv --without-pip $h6Env
if ($LASTEXITCODE) { throw 'Python setup failed' }
$h6Py = Join-Path $h6Env 'Scripts/python.exe'
& $h6Py -I -B -c "import sys,sqlite3,tkinter; assert sys.version_info[:2]==(3,14); print(sys.version,sqlite3.sqlite_version,tkinter.TkVersion)"
if ($LASTEXITCODE) { throw 'Runtime check failed' }
& $h6Py -I -B SoftwareProject2026/tests/check_h6_workflow.py
if ($LASTEXITCODE) { throw 'Maintenance configuration check failed' }

$h6Input = Join-Path $env:TEMP ('MQ-H6-input-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $h6Input | Out-Null
$h6OldZip = Join-Path $h6Input 'MillionaireQuiz-H5.zip'
Invoke-WebRequest -Uri 'https://github.com/Stepigor98/MillionaireQuiz/releases/download/v1.0/MillionaireQuiz-H5.zip' -OutFile $h6OldZip
$h6Tool = Join-Path $h6Repo 'SoftwareProject2026/tests/h6_handover.py'
& $h6Py -I -B $h6Tool prepare --repo $h6Repo --revision $h6Sha --old-zip $h6OldZip --runner 'Igors Stepanenko / Stepigor98'
if ($LASTEXITCODE) { throw 'Artifact preparation failed' }
$h6Lab = (Resolve-Path (Read-Host 'Absolute Lab path printed by prepare')).Path
```

With a legacy launcher, use `py -3.14` instead of `pymanager exec -3.14` only after verifying it selects 3.14. No pip dependencies are needed for desktop. The tool checks the old digest, embedded commit IDs, unchanged application/test inputs, and records the candidate ZIP hash and extracted file hashes in `handover.json`. Exports include README, tests, CI and runbook, excluding local data/caches. It prepares targets only; it performs no retirement.

Run check_h6_workflow.py in the full clone only. The ZIP lacks Git history. From the fresh candidate export compile/import and run the retained checks:

```powershell
Push-Location (Join-Path $h6Lab 'MQ6-NEW/SoftwareProject2026')
try {
    & $h6Py -I -B -c "from pathlib import Path; import sys; [compile(p.read_bytes(), str(p), 'exec') for p in Path('.').rglob('*.py')]; sys.path.insert(0, 'MillionaireQuiz_Folder'); from main import App; print('Compile/import PASS:', App.__name__)"
    if ($LASTEXITCODE) { throw 'Compile/import failure' }
    & $h6Py -I -B -m unittest discover -s tests -v
    if ($LASTEXITCODE) { throw 'Unit failure' }
    & $h6Py -I -B tests/h4_sqlite_compatibility.py $h6Repo
    if ($LASTEXITCODE) { throw 'Compatibility failure' }
    foreach ($attempt in 1..5) {
        & $h6Py -I -B tests/gui_smoke.py
        if ($LASTEXITCODE) { throw 'GUI failure' }
    }
} finally { Pop-Location }
```

Require 20 unit passes, the preserved error/trust results and all five GUI markers in each of five processes. Use [H6 CI inspection](../evidence/H6.md#verify-published-ci) on the final candidate/attempt; a green badge alone does not establish warning removal.

### Two targets and safe retirement plan

`MQ6-OLD` is published v1.0 and `MQ6-NEW` is the candidate. Their absolute `Launch.ps1` paths and PIDs are recorded on launch. Each child binds its own absolute `data/OLD.db` or `data/NEW.db` before importing the adapter. Both stores, their preserved copies and the seed remain outside both code directories. H6-SYNTHETIC-10 retains IDs 48–57. Record the new lab's seed digest; both stores and their preserved copies must match it. The Frontend digest above identifies its own verified lab.

```powershell
$oldLauncher = Join-Path $h6Lab 'MQ6-OLD/Launch.ps1'
$newLauncher = Join-Path $h6Lab 'MQ6-NEW/Launch.ps1'
& $oldLauncher
if ($LASTEXITCODE) { throw 'OLD launch failed' }
& $newLauncher
if ($LASTEXITCODE) { throw 'NEW launch failed' }
& $h6Py -I -B $h6Tool check --lab $h6Lab
if ($LASTEXITCODE) { throw 'Handover state changed' }
```

In each window use Start Game, enter a test name and Start. Verify first Tab to A, Tab/Shift+Tab on the active page, Space/mouse 50/50 retaining A/D, blocked repeat, D advancing with four choices and spent lifeline, Menu/replay reset and three D answers followed by EUR 100 cash-out. Inspect readability at 760 × 550 and close normally. The checks compare closed-file snapshots; GUI smoke is separate from physical input.

**Tester only, after independently accepting NEW:** close both recorded application processes and preserve the lab. Confirm `$h6Lab` is the newly prepared disposable lab, the parent of `MQ6-OLD`; stop if `OLD.disabled` exists. Rename only that code directory to `OLD.disabled`. Retry the identical original `$oldLauncher` command and record path-not-found, failed start and no new OLD process. Do not count this expected failure as a release failure. Relaunch `$newLauncher`, repeat its journey and run:

```powershell
& $h6Py -I -B $h6Tool check --lab $h6Lab --old-disabled
if ($LASTEXITCODE) { throw 'Retirement verification failed' }
```

This checks preserved OLD sources, both original data snapshots, backups, archives and the v1.0 tag while requiring the original OLD path to be absent. Record commands, times, PIDs, hashes and outcomes in H6 evidence. No retirement is claimed by this Frontend entry. On failure retain evidence; reverse the rename only if the original OLD path is vacant. Keep archives, history and all data.

### Recovery assumptions and release notes draft

Adapter, schema, absolute DB override, SQLite 3.50.4 and the closed-store backup procedure are unchanged; reuse the [independently executed H5 rollback/restore evidence](../evidence/H5.md#independent-recovery-by-igors-stepanenko-stepigor98). Python 3.14.11/Tk 9.0.5 were checked on both exports. This is no new recovery execution. Repeat affected restore/rollback steps if storage, SQLite engine, backup or path assumptions change.

Proposed v1.1 notes: update the two CI action runtimes to Node.js 24; preserve desktop behavior and packaging; provide reproducible handover and isolated retirement instructions. Publication awaits the final checks below. Known limits: closed synthetic SQLite only, no concurrent-write or large-dataset verification, full accessibility and optional Streamlit excluded. Five runs provide no population reliability estimate.

Reuse the [H5 recovery commands](#backend-trust-and-recovery-commands) for an isolated rehearsal. H5 returned from H3 to the same H5 version with separate stores. Restore used a closed synthetic source, a separate backup and a previously absent target. Compare integrity, ordered rows and hashes, then verify progression and replay. Stop on mismatch. H6 preserved copies alone do not prove a new restore. For a failed H6 deployment, stop NEW and use the verified v1.0 archive with separate disposable data.

### Proposed v1.1 release checklist

- [x] [Scope, regressions and independent reviews](../evidence/H6.md) checked through Tester evidence. Only the disposable OLD entry point was disabled.
- [ ] After manual commit, record the full SHA separately. Review the final diff and confirm only the intended documentation changed since 9cbecd05.
- [ ] Verify [exact-SHA CI](../evidence/H6.md#verify-published-ci), including runner compatibility, all required steps and zero targeted warnings.
- [ ] In a fresh full clone with v1.0 available, use the artifact procedure above with the final SHA and actual operator name. Record the new ZIP hash and embedded SHA. Exclude local_data and bytecode. Never reuse the earlier handover hash for a new build.
- [ ] User 4 independently verifies that ZIP, launch, regression and error checks, GUI, data preservation and rollback instructions. Record their decision and evidence URL. Stop on any failure or missing result.
- [ ] Owner checks tag and release availability again, then publishes only the verified artifact after acceptance. Verify the downloaded digest and tag target against the recorded values.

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

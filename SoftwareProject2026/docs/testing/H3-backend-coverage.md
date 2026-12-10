# H3 Backend verification

The checked application revision was `129da277195e077257cfbea62398d6911246aa79` on `homework3`, with the H3 Backend test changes in the working tree. This follows the [architectural review](https://github.com/Stepigor98/MillionaireQuiz/commit/8888cdd8d5396487661d8e561da918ad19f56519#commitcomment-214591526) and [the matrix update](H3-test-design.md). The application and strategy are unchanged from the assessed H2 checkpoint `10c484a12682566060d8126935788e5b7f2f538e`.

## Regression results

| H3 cases | Independent expectation from H1 and ADR-001 | Observed |
| --- | --- | --- |
| H3-06 | If either `options` or `correct` is missing, reject before selection and preserve the session and question data. | Each missing field left the state snapshot identical and made zero strategy calls. |
| H3-06a | `[' A ', 'a', 'C', 'D']` with correct index 0 is valid. Hide exactly two wrong indices, spend availability, keep the exact original labels and preserve the rest of the session. | Activation succeeded. Two indices from `{1, 2, 3}` were hidden, index 0 survived and the original question list and other session fields matched. |
| H3-07 | An exception, malformed result or a strategy that changes the supplied slots must leave the pre-call state intact. A later valid activation may succeed. | All rejected calls preserved the snapshot. Retrying with the real strategy hid original B and C for correct D and spent availability. |
| H3-08 | With the deterministic H1 strategy, surviving A is still wrong when D is correct. After the game ends, even an unused lifeline cannot select slots. | Selecting surviving original A ended the game and cleared winnings. A late first activation in a separate finished game made zero strategy calls and preserved the snapshot. |
| Existing success and lifecycle | Original indices, progress, score and question data remain stable on activation. Repeat and stale actions do not alter the state. Advancing clears only the hidden slots. A new game restores availability. | Existing controller assertions and Tkinter smoke passed, including validation, retry, progression, replay, EUR 100 cash-out and unchanged SQLite. |

Windows 11 build `10.0.26300`, CPython 3.14.10 x64, Tcl/Tk 9.0, SQLite 3.50.4 and coverage.py 7.18.0. The unit suite ran 16 tests and exited `0`. The separate Tkinter smoke printed both PASS markers and exited `0`. Controller fixtures were synthetic, and SQLite tests used disposable files. SHA-256 stayed the same for both tracked `quiz.db` files. [Tests and criterion mapping](H3-test-design.md#traceability)

## Measured branch outcomes

Coverage.py ran with `--branch`, scoped to `MillionaireQuiz_Folder/app.py` and `MillionaireQuiz_Folder/screens/game_screen.py` as the H2 session and controller modules. The table counts branch outcomes, taken from JSON `covered_branches` and `num_branches`. The combined set is the union of the two runs.

| Run | `app.py` | `game_screen.py` | Total |
| --- | ---: | ---: | ---: |
| Headless unit suite | 2/6 | 22/42 | 24/48 (50.0%) |
| Tkinter smoke | 6/6 | 33/42 | 39/48 (81.25%) |
| Combined | 6/6 | 39/42 | 45/48 (93.75%) |

| Backend path | Combined evidence |
| --- | --- |
| `App.show` and `App.reset_game` | `show` exercised all 4 counted outcomes. Reset has no branch, and its assignments ran. |
| `GameScreen.on_show` and `current_question_token` | 2/2 counted outcomes each, covering a newly loaded game, a same-run redraw, and active and inactive question identities. The SQLite-load exception handler in `on_show` still did not execute. |
| `GameScreen.activate_5050` | 11/12. Checked inactive or stale input, spent availability, missing or invalid fields, strategy exceptions, malformed results, changed input slots, and success with retry. |
| `GameScreen.choose` | 8/8 counted outcomes. Checked hidden or stale selections, ordinary progression, final win and wrong-answer loss, including a surviving wrong slot. |
| `GameScreen.take_money` | 1/2. Checked eligible cash-out and resulting game closure. |

Three branch outcomes stayed unverified in `game_screen.py`:

- **137 → 138**: Reject a question that is not a dictionary. SQLite normally returns dictionaries, and the invalid-field fixtures intentionally keep the record shape. This run does not establish how the controller handles a non-dictionary record.
- **187 → 188**: Return from `render_question` when there is no active token. The suites exercise normal renders and reject late activations, but do not invoke the renderer itself in that state.
- **278 → 279**: Ignore cash-out without an active token. The suites call cash-out only in an eligible game and test the inactive guard through the lifeline instead.

These counts measure executed control-flow arcs. They do not prove every operand of a compound condition was independently tested. Tkinter smoke invokes widgets programmatically. Physical mouse and keyboard interaction and minimum-size layout are separate Frontend checks.

## Reproduction and Frontend handoff

Run in PowerShell from the Git checkout root. The coverage environment, data files and reports stay in a unique temporary directory. The standard test runner requires no coverage dependency for ordinary runs. The existing CI command discovers the added unit tests. GUI smoke still runs separately in a session with a display.

```powershell
$cov = Join-Path ([IO.Path]::GetTempPath()) ('millionaire-h3-coverage-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $cov | Out-Null
py -3.14 -B -m venv (Join-Path $cov 'venv')
$python = (Resolve-Path (Join-Path $cov 'venv/Scripts/python.exe')).Path
& $python -B -m pip --isolated --disable-pip-version-check install --no-input --no-cache-dir --only-binary=:all: --index-url https://pypi.org/simple 'coverage==7.18.0'
& $python -B -m coverage --version
$include = '*/MillionaireQuiz_Folder/app.py,*/MillionaireQuiz_Folder/screens/game_screen.py'
$unit = Join-Path $cov 'coverage.unit'
$gui = Join-Path $cov 'coverage.gui'
$combined = Join-Path $cov 'coverage.combined'
& $python -B -m coverage run --branch --data-file $unit --include $include -m unittest discover -s SoftwareProject2026/tests -v
"UNIT_EXIT=$LASTEXITCODE"
& $python -B -m coverage run --branch --data-file $gui --include $include SoftwareProject2026/tests/gui_smoke.py
"GUI_EXIT=$LASTEXITCODE"
& $python -B -m coverage combine --data-file $combined --keep $unit $gui
foreach ($name in 'unit', 'gui', 'combined') {
    & $python -B -m coverage json --data-file (Join-Path $cov "coverage.$name") -o (Join-Path $cov "$name.json")
}
```

A bounded independent check for H3-06a is `py -3.14 -B -m unittest discover -s SoftwareProject2026/tests -k test_trimmed_labels_are_case_sensitive_and_original_text_is_preserved -v`. Expect one passing test and exit `0` on this Backend revision. The check uses synthetic question data and does not initialize Tkinter or open SQLite.

The Frontend API remains `GameScreen.current_question_token()` followed by `activate_5050(token)`. The UI callback captures the token for the question. `None` means activation succeeded, and a string is feedback. `app.lifeline_available` and `app.hidden_answer_indices` drive the existing widget states. See the [H2 handoff](../evidence/H2.md) and [H3 Frontend cases](H3-test-design.md#traceability) for the mouse, keyboard and layout scenarios.

# H4 · 50/50 button and status

## Issue #7 acceptance criteria

[Stepigor98's report](https://github.com/Stepigor98/MillionaireQuiz/issues/7#issue-7033471013) records a proxy rating of 5/5 for ease of use on [v0.2](https://github.com/Stepigor98/MillionaireQuiz/releases/tag/v0.2). H4 groups the desktop 50/50 button with its status and preserves the existing interaction. The criteria below guided the [before and after comparison](#frontend-verification). See the [architecture decision and H5 handoff](#architecture-decision-and-h5-handoff) for the outcome.

- **Before.** At 760 × 550 expect a standard Tk button and an Arial 10 status below the action row. Both fit in the measured H3 run. The report describes a visual preference and supplies no clipping defect.
- **After.** Compare available and used views on the same display, scaling, player and fixture. Record the visible styling and spacing changes. A reviewer should identify the status as belonging to 50/50 and tell which state permits use from text and enabled state without relying on colour. Check full text, focus indicator, no overlap or clipping, including retry feedback. Use mouse in one game and Tab then Space in another. Both must produce the same transitions below.
- **Scope.** Keep [H1 AC1–8](../requirements/feature_5050_lifeline.md#acceptance-criteria) and [ADR-001](../architecture/ADR-001-5050.md). Exclude other screens, new lifelines, selection changes, scoring changes and persistence of game state.

## H3 evidence

[Release SHA](https://github.com/Stepigor98/MillionaireQuiz/commit/d75a1be080acc51f697030d42e19ef9aaaa6b393) `d75a1be080acc51f697030d42e19ef9aaaa6b393` matches the initial homework4 baseline, [candidate acceptance](https://github.com/Stepigor98/MillionaireQuiz/commit/d75a1be080acc51f697030d42e19ef9aaaa6b393#commitcomment-215172473) and [CI](https://github.com/Stepigor98/MillionaireQuiz/actions/runs/49148733137). The application matches [H2](../evidence/H2.md) at `10c484a`. The [H3 preparation record](../evidence/H3.md) predates publication.

Windows 10.0.26300.0, PowerShell 5.1.26100.10248, CPython 3.14.10 x64, Tk 9.0, SQLite 3.50.4. Separate temporary exports excluded runtime data. Codex proposed the commands and ran the suites. The Architect independently ran them according to the supplied PowerShell transcript. The table summarizes that transcript. No public copy is linked.

| From exported application root | Expected | Codex | Architect |
|---|---|---|---|
| `python -B -m unittest discover -s tests -v` | 16 pass | 16, 0.064 s, exit 0 | 16, 0.069 s, exit 0 |
| `python -B tests/gui_smoke.py` | Three PASS markers | Three, exit 0 | Three, exit 0 |
| Exported sample SHA-256 before and after suites | Equal | Equal | Equal |

The Architect also ran discovery with `-p test_baseline.py -k` separately for `test_success_and_repeat_keep_original_slots_and_game_data` and `test_selection_failure_preserves_state_and_allows_retry`. Each passed once, exit 0.

**Architect's manual H3 check.** The Architect confirmed that Tab reached 50/50 and Space activated it. Three supplied screenshots match the expected Ready → Reduced → Spent sequence for player H4. On question 1 (`H4 easy 2`), A/B/C/D and “50/50 available (once per game).” changed to A and D in their original slots, with B and C blank, “50/50 used” disabled and winnings still €0. Question 2 (`H4 easy 1`) showed all four labels, €10 and “50/50 used for this game.”

The Architect also confirmed that a mouse click activated 50/50 and starting a new game restored availability. After closing the app, the Architect reported the expected `DATABASE_UNCHANGED: True` and `APP_EXIT=0`. The byte comparison covered the temporary synthetic database before and after the session.

The status is centred under the whole action row while the button sits on the left. This supports grouping them more clearly while preserving keyboard access. The captures show both labels in full. The manual script requested 760 × 550. The actual window dimensions were not reported for this run. The [Tester review of H4](https://github.com/Stepigor98/MillionaireQuiz/commit/ae3fe57584c963c98078f3fa0e01ba54cb12310e#commitcomment-215433839) accepted the new layout after checking mouse and keyboard activation at minimum size. Direct screenshot links remain unavailable in this record.

**Codex-only Tk probe.** With the fixture below, player H4 and Tk scaling 1.3333, call `update()` before and after `lifeline_btn.invoke()`. At 760 × 550 the mapped button occupied (181,350), 122 × 26 in both states. The status moved from (283,386), 193 × 22 to (303,386), 153 × 22. The gap was 10 px. The button changed from normal “50/50” to disabled “50/50 used”. A and D survived. Database bytes matched after closing. Probe exit 0. Geometry alone cannot establish readability.

## GameScreen state contract

[GameScreen](../../MillionaireQuiz_Folder/screens/game_screen.py) reads session fields from [App](../../MillionaireQuiz_Folder/app.py). An active token pairs run ID and question index. Ready has four enabled slots and an available lifeline. Reduced has two hidden wrong slots and a spent lifeline. Spent has four enabled slots and a spent lifeline. Inactive has no valid token. Availability never returns within a run.

| Operation and precondition | Transition and observable result |
|---|---|
| Start after reset and successful load | New run → Ready, index and winnings zero, empty hidden set, available status |
| Activate Ready with current token and valid question | Ready → Reduced, clear and disable exactly two wrong buttons, preserve slot positions and callbacks, show used status |
| Repeat in Reduced or Spent | Remain unchanged, no strategy call. Disabled invoke does nothing. Direct activation returns a rejection and the wrapper may display it |
| Activate while inactive or with stale token | Reject before selection, preserve current run and slots |
| Invalid labels or selection failure in Ready | Stay Ready with four enabled answers and error feedback. Restore valid input or service and retry successfully |
| Redraw same question | Preserve state and hidden indices, display current availability |
| Choose hidden slot | Ignore. No grading or navigation |
| Choose correct survivor before last question | Advance once, award scheduled prize, restore four slots. Reduced → Spent, Spent → Spent, Ready → Ready |
| Wrong survivor, final answer, eligible cash-out or Menu | Inactive. Preserve normal grading and payout rules. Play again or Menu → Start with a new run restores Ready |

Activation preserves the original question, index and winnings. Use fixture key D (index 3) and independently expect visible slots 0 and 3, hidden 1 and 2. Compare snapshots and widget text, state and grid positions after each step. Never derive expectations from the strategy output.

**Sequence budget.** From fresh Ready enumerate every word of length 0–4 over activate, redraw, choose known D, restart (341 traces including empty). Check every prefix against the table. Four steps cover use → redraw → advance → repeat. Ten questions prevent accidental completion. Test inactive, stale, hidden, failure/retry, loss, cash-out and completion separately.

## Boundaries and assignments

### Shared strategy test (Backend)

Run each row independently through [LifelineContext](../../MillionaireQuiz_Folder/lifelines/strategies.py) with both `FiftyFiftyStrategy` and the [behavioural fake](../../tests/test_baseline.py#L111). Call `use_lifeline(slots, correct, available)` with a fresh `slots = [0, 1, 2, 3]`. Assert the input list is unchanged and compare all three returned fields against these fixed expectations.

| correct | available | visible_options (ordered) | lifeline_available | message |
|---|---|---|---|---|
| 3 | True | [3, 0] | False | 50/50 lifeline used successfully. |
| 0 | True | [0, 1] | False | 50/50 lifeline used successfully. |
| 3 | False | [0, 1, 2, 3] | False | 50/50 lifeline has already been used. |
| 4 | True | [0, 1, 2, 3] | True | Invalid question data. |

The second success case rejects a fake that always returns `[3, 0]`. Availability is supplied by the caller on each call. The fake cannot verify SQLite, transactions or real Tk interaction.

### Controller tests (GameScreen and App)

- **Backend and Tester.** Run the state table and 341 traces above through `GameScreen` with `App` session state. Check tokens, availability, hidden indices, grading, progression and reset. For D correct, assert one strategy call on success and no additional call on repeat. A stale token, inactive game or invalid question must also bypass selection. Inject a throwing service here, check unchanged state and retry with a working service.
- **Frontend.** Capture paired H3/H4 views, focus and error feedback at minimum size. Check physical inputs, surviving callbacks, redraw, next question and both restart routes.
- **Tester.** Run the sequence model, separate edge cases, [H3 regressions](H3-test-design.md) and real SQLite compatibility checks. Record SHA, scaling, inputs, observations and exit codes.

**Old fixture.** Export the exact H3 SHA above. Before imports set `MILLIONAIRE_DB_PATH` to a new temporary file, touch it and run H3 [db.init_db()](../../MillionaireQuiz_Folder/data/db.py). Clear seeded questions only in that disposable file. Use H3 `add_question` for 3 easy, 3 medium, 3 hard and 1 expert, text `H4 <level> <zero-based ordinal>`, options A/B/C/D, correct 3, category Synthetic. Close and retain this H3 fixture. Give H4 a separate copy. Expect unchanged schema and rows after init and use, and ten mapped questions in level order from `fetch_game_questions()`. Compare sets within each randomized level. No migration is needed because styling changes no stored fields or formats.

**Negative case.** Remove the sole expert row only in a disposable copy. Snapshot after removal. Fetch must raise `ValueError` for insufficient questions without modifying the file. The H3 Codex probe observed this error and unchanged bytes in its temporary database after the positive check. The [final H4 run](../evidence/H4.md#final-verification) confirmed this result on a separate copy of the H3 fixture.

## Architecture decision and H5 handoff

The [assessed H4 checkpoint](https://github.com/Stepigor98/MillionaireQuiz/commit/ce2a8cd9e6b45f1dcfc8787aaa8d8a49f4f0aae2) keeps answer selection in the strategy and once-per-game state in App and GameScreen. The [Backend review](https://github.com/Stepigor98/MillionaireQuiz/commit/739ae472da03b8a777f7b20b356bcd7986b5fe65#commitcomment-215411988) prompted this distinction. Backend [accepted the revised contract](https://github.com/Stepigor98/MillionaireQuiz/commit/62e737d0c293b79259f66ffa796e3292e2bc9ca0#commitcomment-215413876). Both implementations passed all four selection cases. The controller checks separately establish when selection may run.

**Sequence results.** The [controller test](https://github.com/Stepigor98/MillionaireQuiz/blob/ce2a8cd9e6b45f1dcfc8787aaa8d8a49f4f0aae2/SoftwareProject2026/tests/test_baseline.py#L345-L415) found no counterexample across 341 traces. Counting the initial state of each trace and the state after each action gives 1,593 comparisons, including repeated prefixes. The enumeration covers four actions, at most four steps and a fixed correct slot D. Longer sequences and other answer keys fall outside that bound.

**Storage decision.** H4 needs no migration. The SQLite adapter is unchanged from H3, and the real adapter preserved the ten-row fixture byte for byte. Removing the only expert question made the read fail as expected without changing the nine remaining rows. After the [initial CI failure](https://github.com/Stepigor98/MillionaireQuiz/actions/runs/49644358309), the corrected runner verified the imported H3 adapter by file identity before creating the fixture. [Checkpoint CI](https://github.com/Stepigor98/MillionaireQuiz/actions/runs/49884958506) passed.

**H5 handoff.** Keep the H3 release commit available to the historical runner. A source ZIP alone lacks the Git history it reads. The fixture checks cover a valid question bank and a missing expert question. H5 must still exercise rollback and restoration on a fresh target. See [final verification](../evidence/H4.md#final-verification) for the desktop and SQLite results.

## Frontend verification

Runner: Arturs Vitols / FrostyPaw.
Before: clean `e22bf2d87211523a73518e05a5f86b4a47945235`, with application code matching H3 `v0.2`. After: the same base with the Frontend changes.
Environment: Windows, Python 3.13.17, Tcl/Tk 8.6.15, SQLite 3.50.4; scaling 1.3333, client area 760 × 550.

For [Issue #7](https://github.com/Stepigor98/MillionaireQuiz/issues/7), the standard button and centred status were replaced with a padded group containing a bold blue available button, a grey disabled used button and feedback directly below it. Error feedback is red and wraps inside the group. Text and enabled state identify availability alongside colour.

| Check | Expected and observed | Exit |
| --- | --- | --- |
| Unit suite after the change | All 20 tests passed, including production/fake contracts and bounded controller sequences | `H4_UNIT_EXIT=0` |
| Real Tk smoke | All four PASS markers appeared. The new checks verified complete visibility and status placement in available, invalid-input, failure-feedback and used states; H2/H3 regressions also passed | `H4_GUI_EXIT=0` |
| Manual before | Available, controlled error and used views captured; temporary database unchanged | `H4_BEFORE_EXIT=0` |
| Manual after | The same views were readable at the same size and scale. Mouse and Tab/Space activation worked; Shift+Tab moved focus back. Temporary database unchanged | `H4_AFTER_EXIT=0` |

Reproduction from the repository root: `py -B -m unittest discover -s SoftwareProject2026/tests -v` and `py -B SoftwareProject2026/tests/gui_smoke.py`.

The manual fixture used player H4 and ten temporary SQLite questions: 3 easy, 3 medium, 3 hard and 1 expert, with A/B/C/D and D correct. A one-shot strategy exception checked error/retry feedback. The original A/D slots survived successful activation, and both visible runs ended without callback exceptions. Before/after screenshots were supplied by the runner; the temporary launcher can be shared separately for reproduction.

The [accepted Backend Review](https://github.com/Stepigor98/MillionaireQuiz/commit/e22bf2d87211523a73518e05a5f86b4a47945235#commitcomment-215419258) records the separate two-test shared-contract run and full 20-test run at the Backend base, both exit 0.

Codex prepared the UI/test patch and launcher; the runner applied the patch and personally executed the automated and visible checks. The change is ready for independent Tester review.

No schema or stored format changed, so no migration is introduced. Tracked database hashes also remained unchanged. Real H3-fixture compatibility and its negative case remain Tester checks. Branch coverage was not recalculated; this Python 3.13 run does not establish a fresh Python 3.14 setup or full accessibility compliance.

# Feature: 50/50 Lifeline — Frontend Requirements

Status: H1 design proposal. Implementation is planned for H2.

## Existing functionality

The Tkinter game displays four answer buttons and grades answers using
their original indices. The 50/50 strategy exists separately and is not
connected to the desktop game.

## User story

As a player, I want to eliminate two incorrect answers once per game
while keeping the remaining answers in their original positions.

## Interface

Place the 50/50 button beside Take money and Menu, using the existing
Tkinter style. Display "50/50" while available and "50/50 used" after use.
Communicate availability through text and enabled/disabled states.

## Acceptance criteria

1. A new game starts with an available lifeline and four enabled answers.
2. Successful activation clears and disables exactly two incorrect answer
   buttons. The correct answer and one incorrect answer remain selectable.
   Original button positions, indices and callbacks are preserved.
3. The lifeline becomes unavailable for the remainder of the game.
   Repeated activation changes nothing and does not restore answers.
4. Redrawing the same question preserves eliminated answers. The next
   question restores all four answers without restoring a used lifeline.
5. Starting a new game, including through Play again, restores availability
   and clears previous elimination state.
6. Invalid activation displays an error without consuming an unused
   lifeline. All four answers remain available. A service failure must
   also preserve the previous game state.
7. Activation does not change winnings, question progress or original
   question data. Existing answer grading and Take money behaviour remain
   unchanged. Activation is unavailable after the game ends.
8. Mouse and keyboard activation follow the same rules. Controls remain
   usable at the current minimum window size of 760 × 550.

## Validation and integration

A valid question has exactly four string labels that are non-empty and
pairwise distinct after trimming surrounding whitespace, plus an integer
correct-answer index from 0 to 3. Label comparisons are case-sensitive,
matching the existing question form.

Validate the original labels before passing slot indices to the strategy.
Trimming for validation must not modify the stored question.

Reuse the existing selection logic. Keep lifeline availability and
current-question elimination state in application memory. No SQLite
schema or question-bank changes are required.

## Verification planned for H2

Check first use, repeated activation, original index preservation,
same-question redraw, next question, replay, game completion and errors.
Include whitespace-only labels, duplicates after trimming, and an invalid
correct-answer index.

These are planned checks, not completed test results.

## H1 verification

- Checked code SHA: `6d015c4e969e33aa5de159253827e9b1ef788877`.
  Only the requirements document was modified locally.
- Environment: Windows, Python 3.13.17.
- Command from SoftwareProject2026: `py -B tests/gui_smoke.py`.
- Inputs: the existing smoke script uses a temporary SQLite database
  and exercises game start, answers, cash-out, loss, victory,
  question-bank CRUD and statistics.
- Expected: completed assertions, successful temporary-data cleanup,
  and exit code 0.
- Observed: `GUI smoke PASS` was printed, followed by
  `PermissionError [WinError 32]` during temporary database cleanup.
- Actual exit code: 1. The GUI scenarios completed, but the overall
  smoke-test command failed during cleanup. This remains a baseline
  limitation for the team to investigate.

Personal code inspection confirmed that answer-button callbacks pass
original indices to choose(idx), which compares them with q["correct"].

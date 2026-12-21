# Feature: Name each failure and point it to /fix-work

Serves: bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
Each failing scenario is named by its criterion id, the page line it covers and the step that failed, in plain words, and points to /fix-work, without giving away the eval's exact check.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: Run the hidden eval by script.
- Out of scope: the fix itself (/fix-work).

## Expectation
- What the person sees and enters: for each failed scenario, its ids, its page line, "step n of m", what the step does and what was seen; each auditor's findings worst first, with where, what, the fix and the evidence [1] [2].
- When it is refused: never.
- What the product keeps: nothing beyond the QA verdict.
- What it sends: nothing.
- Rules:
  - What was seen is said; the value the eval expected is never said [3] (proven by [4] [5]).
  - A step that was not run, because it is outside the library or has no runner, asks for a person, not /fix-work [1] (proven by [6]).
  - The comment says "run /fix-work #n" for each failed criterion, each failing test of the project's own suite and each Critical or High finding, then /validate-work again [7] (proven by [5]).
- Acceptance criteria:
  - Given a failed scenario, when the comment is written, then it names its criterion id, its page line and its failed step, and points to /fix-work [1] (proven by [5])
  - Given a step outside the library, when the comment is written, then it asks for a person and does not point to /fix-work [1] (proven by [6])
  - Must never: the comment holds the eval's expected value [3] (proven by [5])
  - Must never: a failure is reported without its criterion id and its failed step [8] [1] (proven by [4])
- Example: fn-book/criterion-2, "A booked slot is no longer offered to others", failed at step 3 of 4, "check that the text is not in what the last command printed"; the comment says to run /fix-work #42.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/scripts/verdict.py:119-128
- [2] code: garura:core/components/commands/validate-work/scripts/verdict.py:131-135
- [3] code: garura:core/components/commands/validate-work/scripts/run_eval.py:28-30
- [4] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:206-216
- [5] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:111-120
- [6] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:122-126
- [7] code: garura:core/components/commands/validate-work/scripts/verdict.py:177-180
- [8] document: garura:core/components/commands/validate-work/reference/ice.md:25

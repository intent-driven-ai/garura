# Feature: Close the run as done or incomplete, in plain words

Serves: bi-33   ·   Stage: confirmed - 2026-12-21

## Intent
Each run ends with one verdict, done or incomplete, decided by a written rule and said in plain words, so the person knows at once whether to trust it and what is missing.

## Context
- Who: the command, at its last step; a person who relies on the work reads the close (A8) [1].
- Depends on: A8.
- Read first: bi-33; fn-prove-steps-in-order; fn-find-agent-leaks.
- Out of scope: the run record (fn-write-run-record); the settings (C20).

## Expectation
- What the person sees and enters: "Every step of the run was done, in order." or "The run is incomplete." with each thing missing; then the warnings, what was turned off and what was left out [2].
- When it is refused:
  - Check the run > never started
  - Check the run > something missing
- What the product keeps: the run check's result; the status of the command's run, done or incomplete, with its words [3].
- What it sends: nothing beyond the close.
- Rules:
  - Done only when nothing is missing or out of order, no agent leaked and every stop is answered [4].
  - Unchecked agents make a run incomplete (Q22) [12]; today it closes as done [4].
  - A run with a step missing stays open, to be done and checked again [3].
  - A list of steps that cannot be read is never a pass [5].
  - At evidence off nothing is checked, and the close says so [6].
- Acceptance criteria:
  - Given a whole run, when it is checked, then the status reads done [4] (proven by [7])
  - Given a run never started, when it is checked, then it closes as incomplete [1] (proven by [8])
  - Given a missing step, when the run is checked, then the run stays open [3] (proven by [9])
  - Must never: a run whose list of steps cannot be read closes as done [5] (proven by [10])
  - Must never: a run with any step left out closes as done, at any depth [4] (proven by [11])
- Example: /review-work closes "The run is incomplete. no agent was started from code-reviewer-2.md."

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/run_check.py:1204-1208
- [2] code: garura:core/components/commands/_shared/run_check.py:1116-1134
- [3] code: garura:core/components/commands/_shared/run_check.py:1137-1147
- [4] code: garura:core/components/commands/_shared/run_check.py:1086-1091
- [5] code: garura:core/components/commands/_shared/run_check.py:73-77
- [6] code: garura:core/components/commands/_shared/run_check.py:1192-1195
- [7] test: garura:core/components/commands/_shared/test_run_check.py:79-84
- [8] test: garura:core/components/commands/_shared/test_run_check.py:169-173
- [9] test: garura:core/components/commands/_shared/test_run_check.py:461-467
- [10] test: garura:core/components/commands/_shared/test_run_check.py:181-183
- [11] test: garura:core/components/commands/_shared/test_manifest_support.py:556-590
- [12] person: statement-2026-12-21-c20.md:1

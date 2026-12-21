# Feature: Say plainly what could not be checked

Serves: bi-33   ·   Stage: confirmed - 2026-12-21

## Intent
When the session's record cannot be read, or an agent's own record is gone, the run closes as incomplete and says that what the agents opened was not checked, so a run never says done for more than was checked [9].

## Context
- Who: the command's check, at the close; a person who relies on the work reads it (A8) [1].
- Depends on: A8.
- Read first: bi-33; fn-find-agent-leaks; fn-close-run.
- Out of scope: why the record cannot be read.

## Expectation
- What the person sees and enters: the close ends with "What the agents opened was not checked: <why>." [2].
- When it is refused: none.
- What the product keeps: in the run check's result, that the leaks were not checked and why, and for the stop that the typed words were not checked; in a short record, "What the agents opened was not checked." [1] [3] [4].
- What it sends: nothing beyond the close.
- Rules:
  - Such a run closes as incomplete, never as done, and says the agents were not checked (Q22) [9].
  - Today it closes as done [5] [6].
  - "No agent read what it may not see." is said only when it was checked [2].
- Acceptance criteria:
  - Given no session record, when the run is checked, then the leaks read "not checked" and the stop's words "not checked" [1] (proven by [7])
  - Given an agent whose own record is gone, when the run is checked, then the close says what was not checked [1] (proven by [8])
  - Given no session record and every step done, when the run is checked, then it closes as incomplete and says the agents were not checked [9]
  - Must never: the close says no agent read what it may not see when that was not checked [2] (proven by [7])
  - Must never: a run whose agents were not checked closes as done [9]
  - Must never: a short record leaves out that the agents were not checked [4] (not proven by a test)
- Example: a session record cannot be read at the close; /design-tech closes "The run is incomplete. What the agents opened was not checked: the session record cannot be read."

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/run_check.py:1080-1085
- [2] code: garura:core/components/commands/_shared/run_check.py:1126-1129
- [3] code: garura:core/components/commands/_shared/run_check.py:963-965
- [4] code: garura:core/components/commands/_shared/run_check.py:1174-1175
- [5] code: garura:core/components/commands/_shared/run_check.py:1086
- [6] document: garura:README.md:56-58
- [7] test: garura:core/components/commands/_shared/test_run_check.py:451-459
- [8] test: garura:core/components/commands/_shared/test_run_check.py:441-449
- [9] person: statement-2026-12-21-c20.md:1

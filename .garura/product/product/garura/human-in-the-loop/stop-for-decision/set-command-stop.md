# Feature: Set whether a command stops for a person

Serves: bi-32   ·   Stage: confirmed - 2026-12-21

## Intent
A team says, one command at a time, whether the command waits for a person, and a missing or unclear switch still waits.

## Context
- Who: a person of the team, who edits the project's settings of Garura in the project; no sign-in [1].
- Depends on: A7.
- Read first: bi-32; the rules of this capability.
- Out of scope: what a command does when its stop is off (fn-go-on-past-skipped-stop); depth and evidence (C20).

## Expectation
- What the person sees and enters: one line for each of the ten commands, on or off, each with a word on what its stop approves [1].
- When it is refused:
  - Skip a stop > the switch is on
- What the product keeps: the person's stops, one switch per command, in the project's settings of Garura [1].
- What it sends: nothing.
- Rules:
  - A switch the settings lack takes the command's own default; with no settings at all every stop is on [2] [3].
  - Any value but off, false or no means on [2].
  - The merge's switch may be off: the work then lands with no yes, and a file nobody can place is left out (person: Q9) [1].
- Acceptance criteria:
  - Given /merge-work set to off and /shape-work not named, when each switch is read, then the merge is off and the plan is on [2] (proven by [4])
  - Given no settings file, when the merge's switch is read, then it is on [2] (proven by [5])
  - Must never: a stop is skipped while its switch is on [6] (proven by [7])
  - Must never: a value other than off, false or no turns a stop off [2] (not proven by a test)
- Example: a team sets /review-work to on; the next review waits for a person's yes before its verdict is posted, while /build-work, still off, goes on.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:116-129
- [2] code: garura:core/components/commands/_shared/tracker.py:169-172
- [3] code: garura:core/components/commands/_shared/run_check.py:506-507
- [4] test: garura:core/components/commands/_shared/test_tracker.py:55-56
- [5] test: garura:core/components/commands/_shared/test_tracker.py:58-61
- [6] code: garura:core/components/commands/_shared/run_check.py:508-509
- [7] test: garura:core/components/commands/_shared/test_run_check.py:203-205

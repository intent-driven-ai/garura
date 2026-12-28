# Feature: Stop a task that weakens the quality bar

Serves: bi-42   ·   Stage: confirmed - 2026-12-21

## Intent
Before a task is ticked or committed, the floor guard reads everything it changed and stops it on any of the five weakening moves, so no task passes by lowering the bar.

## Context
- Who: the product runs the guard; the person decides what to do with a finding [1].
- Depends on: none.
- Read first: the capability's rules; the quality bar.
- Out of scope: the review of the whole change.

## Expectation
- What the person sees and enters: each finding with its move, file, line and text [1] [2].
- When it is refused:
  - End the task > weakened bar
  - End the task > guard cannot run
- What the product keeps: the guard's answer for the task [2].
- What it sends: nothing.
- Rules:
  - The moves: a threshold lowered, a strict setting or lint rule weakened, or a bar line taken out; a test skipped, deleted or losing assertions; a new suppression comment; a stub, empty catch or TODO outside tests; a new exception row [3].
  - Tightening is silent, and an assertion moved to another test file is not lost [3] (proven by [4] [5]).
  - Garura's installed files and run records are not read; their count is named [3] (proven by [6]).
  - A guard that cannot run leaves the task unclean; with the guard off it does not run, and the reply says it stays owed [2] [7].
  - A finding is never undone by hand [1].
- Acceptance criteria:
  - Given a lowered coverage threshold, when the guard runs, then it names move 1 [3] (proven by [8])
  - Given an added skip, when the guard runs, then it names move 2 [3] (proven by [9])
  - Given a weakening change, when the task ends, then nothing is ticked or committed [2] (proven by [10])
  - Must never: a guard that cannot run counts as clean [2] (proven by [11])
  - Must never: a new suppression comment passes [3] (proven by [12])
- Example: to pass, a builder adds a "skip" mark to a slow test; the task stops and names that line.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:108-111
- [2] code: garura:core/components/commands/build-work/scripts/task_step.py:166-177
- [3] code: garura:core/components/commands/_shared/floor_guard.py:11-39
- [4] test: garura:core/components/commands/_shared/test_floor_guard.py:74-77
- [5] test: garura:core/components/commands/_shared/test_floor_guard.py:93-107
- [6] test: garura:core/components/commands/_shared/test_floor_guard.py:210-219
- [7] code: garura:core/config.yaml:96-99
- [8] test: garura:core/components/commands/_shared/test_floor_guard.py:62-65
- [9] test: garura:core/components/commands/_shared/test_floor_guard.py:83-88
- [10] test: garura:core/components/commands/build-work/scripts/test_task_step.py:144-155
- [11] test: garura:core/components/commands/_shared/test_floor_guard.py:262-274
- [12] test: garura:core/components/commands/_shared/test_floor_guard.py:119-125

# Feature: Check the work against the quality bar

Serves: bi-42   ·   Stage: confirmed - 2026-12-28

## Intent
Before a task is ticked or committed, the floor guard stops it on any of the five weakening moves; at each checkpoint and before the run ends, the full suite, the build and the quality bar's checks run on the whole change, so no work passes by lowering the bar [1].

## Context
- Who: the product runs the guard and the checks [2] [3]; a builder fixes a check that fails [3]; the person decides what to do with a finding of the guard [2].
- Depends on: none.
- Read first: bi-42; the capability's rules; the quality bar.
- Out of scope: the review of the whole change.

## Expectation
- What the person sees and enters: nothing while the checks pass; a failure goes to a builder as a round, then the run stops after the tries [3]. Each finding of the guard with its move, file, line and text [2] [4].
- When it is refused:
  - End the task > weakened bar
  - End the task > guard cannot run
  - End a checkpoint > checks missing
  - End a checkpoint > checks old
  - End a checkpoint > a tool is missing
- What the product keeps: the guard's answer for the task [4]; the full tests and build, and each row of the bar with pass, fail or not run, and why [5] [6].
- What it sends: nothing.
- Rules:

  **The guard, before a task ends**
  - The moves: a threshold lowered, a strict setting or lint rule weakened, or a bar line taken out; a test skipped, deleted or losing assertions; a new suppression comment; a stub, empty catch or TODO outside tests; a new exception row [7].
  - Tightening is silent, and an assertion moved to another test file is not lost [7] (proven by [8] [9]).
  - Garura's installed files and run records are not read; their count is named [7] (proven by [10]).
  - A guard that cannot run leaves the task unclean; with the guard off it does not run, and the reply says it stays owed [4] [11].
  - A finding is never undone by hand [2].

  **The checks, at a checkpoint and at the end**
  - How much of the bar runs: types and secrets at light, every row at standard, and every row after every task too at deep [12] [13].
  - When a task since the last checkpoint was raised to standard, every row runs [6] (proven by [14]).
  - The bar's rows skip the test and build commands, which the full suite runs [6].
  - A row with no command, an unfilled value or no tool did not run, and that is never a pass [6] (proven by [15]).
  - A checkpoint commits its tick alone [16].
- Acceptance criteria:

  **The guard, before a task ends**
  - Given a lowered coverage threshold, when the guard runs, then it names move 1 [7] (proven by [17])
  - Given an added skip, when the guard runs, then it names move 2 [7] (proven by [18])
  - Given a weakening change, when the task ends, then nothing is ticked or committed [4] (proven by [19])
  - Must never: a guard that cannot run counts as clean [4] (proven by [20])
  - Must never: a new suppression comment passes [7] (proven by [21])

  **The checks, at a checkpoint and at the end**
  - Given light, when the bar's checks run, then only types and secrets run and the rest are named [13] (not proven by a test of today)
  - Given a row whose tool is not installed, when the checks run, then they fail [6] (proven by [15])
  - Given checks older than the last commit, when the checkpoint ends, then it is refused [16] (proven by [22])
  - Must never: a project with no quality bar passes its checks [6] (proven by [23])
  - Must never: a checkpoint is ticked while a check failed [16] (proven by [22])
- Example: to pass, a builder adds a "skip" mark to a slow test; the task stops and names that line. At the checkpoint the suite passes but the secret scan's tool is missing, so the checkpoint is not ticked.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:9
- [2] code: garura:core/components/commands/build-work/SKILL.md:108-111
- [3] code: garura:core/components/commands/build-work/SKILL.md:114-123
- [4] code: garura:core/components/commands/build-work/scripts/task_step.py:200-211
- [5] code: garura:core/components/commands/build-work/scripts/run_checks.py:45-48
- [6] code: garura:core/components/commands/build-work/scripts/outside_checks.py:10-37
- [7] code: garura:core/components/commands/_shared/floor_guard.py:11-39
- [8] test: garura:core/components/commands/_shared/test_floor_guard.py:74-77
- [9] test: garura:core/components/commands/_shared/test_floor_guard.py:93-107
- [10] test: garura:core/components/commands/_shared/test_floor_guard.py:210-219
- [11] code: garura:core/config.yaml:120-123
- [12] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/config.yaml:91-94
- [13] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/commands/build-work/scripts/outside_checks.py:10-26
- [14] test: garura:core/components/commands/build-work/scripts/test_outside_checks.py:65-68
- [15] test: garura:core/components/commands/build-work/scripts/test_outside_checks.py:73-79
- [16] code: garura:core/components/commands/build-work/scripts/task_step.py:169-177
- [17] test: garura:core/components/commands/_shared/test_floor_guard.py:62-65
- [18] test: garura:core/components/commands/_shared/test_floor_guard.py:83-88
- [19] test: garura:core/components/commands/build-work/scripts/test_task_step.py:147-158
- [20] test: garura:core/components/commands/_shared/test_floor_guard.py:262-274
- [21] test: garura:core/components/commands/_shared/test_floor_guard.py:119-125
- [22] test: garura:core/components/commands/build-work/scripts/test_task_step.py:246-266
- [23] test: garura:core/components/commands/build-work/scripts/test_outside_checks.py:127-133

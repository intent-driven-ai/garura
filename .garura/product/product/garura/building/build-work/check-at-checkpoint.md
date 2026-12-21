# Feature: Check the whole change at each checkpoint

Serves: bi-8, bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
At each checkpoint and before the run ends, the full suite, the build and the quality bar's checks run on the whole change, and the checkpoint is ticked only when they passed after the last commit.

## Context
- Who: the product runs the checks; a builder fixes what fails [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the floor guard, its own feature.

## Expectation
- What the person sees and enters: nothing while it passes; a failure goes to a builder as a round, then stops after the tries [1].
- When it is refused:
  - End a checkpoint > checks missing
  - End a checkpoint > checks old
  - End a checkpoint > a tool is missing
- What the product keeps: the full tests and build, and each row of the bar with pass, fail or not run, and why [2] [3].
- What it sends: nothing.
- Rules:
  - How much of the bar runs: types and secrets at light, every row at standard, and every row after every task too at deep [4] [3].
  - When a task since the last checkpoint was raised to standard, every row runs [3] (proven by [5]).
  - The bar's rows skip the test and build commands, which the full suite runs [3].
  - A row with no command, an unfilled value or no tool did not run, and that is never a pass [3] (proven by [6]).
  - A checkpoint commits its tick alone [7].
- Acceptance criteria:
  - Given light, when the bar's checks run, then only types and secrets run and the rest are named [3] (proven by [8])
  - Given a row whose tool is not installed, when the checks run, then they fail [3] (proven by [6])
  - Given checks older than the last commit, when the checkpoint ends, then it is refused [7] (proven by [9])
  - Must never: a project with no quality bar passes its checks [3] (proven by [10])
  - Must never: a checkpoint is ticked while a check failed [7] (proven by [9])
- Example: the suite passes but the secret scan's tool is missing; the checkpoint is not ticked.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:114-122
- [2] code: garura:core/components/commands/build-work/scripts/run_checks.py:45-49
- [3] code: garura:core/components/commands/build-work/scripts/outside_checks.py:10-26
- [4] code: garura:core/config.yaml:91-94
- [5] test: garura:core/components/commands/build-work/scripts/test_outside_checks.py:59-62
- [6] test: garura:core/components/commands/build-work/scripts/test_outside_checks.py:67-74
- [7] code: garura:core/components/commands/build-work/scripts/task_step.py:135-143
- [8] test: garura:core/components/commands/build-work/scripts/test_outside_checks.py:52-58
- [9] test: garura:core/components/commands/build-work/scripts/test_task_step.py:243-263
- [10] test: garura:core/components/commands/build-work/scripts/test_outside_checks.py:75-81

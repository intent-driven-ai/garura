# Feature: Build a set-up task by its own check

Serves: bi-42   ·   Stage: confirmed - 2026-12-21

## Intent
A task whose Covers is setup installs what the quality bar still needs, with no red test step, and is done when its own Check lines pass and the guard is clean.

## Context
- Who: the builder sets it up; the command runs its checks [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: any criterion of a feature.

## Expectation
- What the person sees and enters: nothing; it is built without asking [2].
- When it is refused:
  - End the task > weakened bar
- What the product keeps: its Check lines as the plan gives them [3].
- What it sends: nothing.
- Rules:
  - It needs no red or green result [4] (proven by [5]).
  - Covering no criterion is no reason to ask [3].
  - It may end with nothing but its tick to commit [6].
- Acceptance criteria:
  - Given a set-up task, when it is picked, then its own Check lines come with it [3] (proven by [7])
  - Given a set-up task with no test results, when it ends, then it is committed [4] (proven by [5])
  - Must never: a set-up task is stopped for covering no criterion [3] (not proven by a test)
  - Must never: a set-up task ends while the guard finds a weakened bar [8] (not proven by a test)
- Example: task 1 installs the lint tool the bar names; its check runs it, and the task ends.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:80
- [2] document: garura:core/components/commands/build-work/reference/ice.md:53
- [3] code: garura:core/components/commands/build-work/scripts/next_task.py:30-33
- [4] code: garura:core/components/commands/build-work/scripts/task_step.py:145-148
- [5] test: garura:core/components/commands/build-work/scripts/test_task_step.py:320-337
- [6] code: garura:core/components/commands/build-work/scripts/task_step.py:202-204
- [7] test: garura:core/components/commands/build-work/scripts/test_next_task.py:155-176
- [8] code: garura:core/components/commands/build-work/scripts/task_step.py:224

# Feature: Order the tasks riskiest first

Serves: bi-41   ·   Stage: confirmed - 2026-12-21

## Intent
The tasks run in an order a builder can follow: what others depend on first, the riskiest as early as it can go, a checkpoint after every three tasks, and the tools the quality bar still needs set up in the first task, so a failure is found before other work rests on it.

## Context
- Who: the delivery lead plans; the product checks the plan [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: building the tasks, which the next command does.

## Expectation
- What the person sees and enters: nothing while it passes [1].
- When it is refused:
  - Shape the work > the plan still fails its check
- What the product keeps: each task's number, what it depends on, its risk (high, medium or low) with why, and the checkpoints between tasks [2].
- What it sends: nothing.
- Rules:
  - Tasks are numbered 1, 2, 3 in order, and a task depends only on tasks that exist and come before it, with no cycle [2].
  - A riskier task never comes after a less risky one it does not depend on [2].
  - A checkpoint follows every three tasks at most, and the last task [2].
  - When the quality bar lists tools under "To set up", task 1 covers "setup" and names each one [2].
- Acceptance criteria:
  - Given a dependency cycle, when the check runs, then it fails [2] (proven by [3])
  - Given a high-risk task after a low-risk one it does not depend on, when the check runs, then it fails [2] (proven by [4])
  - Given a riskier task that depends on the one before it, when the check runs, then it passes [2] (proven by [5])
  - Given tools to set up, when task 1 does not name them, then the check fails [2] (proven by [6])
  - Must never: four tasks follow one another with no checkpoint [2] (proven by [7])
  - Must never: the last task has no checkpoint after it [2] (proven by [8])
- Example: storing the clinic's opening hours comes first, the uncertain reminder by text second, booking third, then a checkpoint.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/shape-work/SKILL.md:65-74
- [2] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:354-395
- [3] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:401-407
- [4] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:412-421
- [5] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:422-431
- [6] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:446-453
- [7] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:432-441
- [8] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:442-445

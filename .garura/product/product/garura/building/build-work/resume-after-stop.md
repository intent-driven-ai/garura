# Feature: Go on after a stop

Serves: bi-9, bi-12   ·   Stage: confirmed - 2026-12-21

## Intent
A run after a stop goes on from the next open task, and a task begun again keeps the start it had, so its own half-done files never count as older work.

## Context
- Who: a developer or tech lead types /build-work again [1].
- Depends on: none.
- Read first: End each task in a commit of its own.
- Out of scope: work someone else left in the tree.

## Expectation
- What the person sees and enters: the task it goes on with [1].
- When it is refused:
  - End the task > mixed file
- What the product keeps: the start of the task [2].
- What it sends: nothing.
- Rules:
  - Begun again and not ended, with no new commit, the start is kept; after a new commit, only the files changed both then and now stay older work [2].
  - An ended task opened again starts anew [2] (proven by [3]).
  - A new run does not keep an earlier run's yes [4].
- Acceptance criteria:
  - Given tasks 1 and 2 are ticked, when the run starts, then it begins task 3 [5] (proven by [6])
  - Given task 3 begun again after a stop, when it ends, then its half-done files are committed as its own [2] (proven by [7])
  - Given a finished task opened again, when it begins, then its start is recorded anew [2] (proven by [3])
  - Must never: a new run starts from the first task when some are ticked [5] (proven by [6])
  - Must never: a yes from an earlier run lets a risky task end [4] (proven by [8])
- Example: a run stops on task 3 for a question; the next /build-work goes on with task 3 and commits the files it had begun.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:27-28
- [2] code: garura:core/components/commands/build-work/scripts/task_step.py:117-129
- [3] test: garura:core/components/commands/build-work/scripts/test_task_step.py:202-213
- [4] code: garura:core/components/commands/_shared/run_check.py:392-395
- [5] code: garura:core/components/commands/build-work/scripts/next_task.py:26-28
- [6] test: garura:core/components/commands/build-work/scripts/test_next_task.py:127-132
- [7] test: garura:core/components/commands/build-work/scripts/test_task_step.py:188-201
- [8] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:293-298

# Feature: Pick the next open task

Serves: bi-42   ·   Stage: confirmed - 2026-12-21

## Intent
The run takes the first open task of the issue whose dependencies are all done, so no task is built before what it needs; after each commit it picks the next one [6].

## Context
- Who: a developer or tech lead types /build-work [1].
- Depends on: none.
- Read first: the capability's rules; the plan and the task list of the issue.
- Out of scope: building the tasks in turn; code repositories (fn-build-own-repositorys-tasks).

## Expectation
- What the person sees and enters: the product, the issue and the depth, each optional [2]; then the task it builds, or that every task is done and /merge-work comes next [3].
- When it is refused:
  - Build the issue's tasks > no task list
  - Build the issue's tasks > the files disagree
  - Build the issue's tasks > nothing can start
- What the product keeps: nothing new; a task's tick is written when the task ends [4].
- What it sends: nothing.
- Rules:
  - A task's dependencies come from its plan block; a checkpoint depends on every task above it [4].
  - A line of the task list with no task number is a note: it is listed and never built [4].
  - Each place the plan and the task list disagree is named, and nothing is built until it is fixed [4] (proven by [5]).
- Acceptance criteria:
  - Given open tasks, when the next task is picked, then exactly one task is given [4] (proven by [7])
  - Given task 3 depends on task 4, when the next task is picked, then task 4 comes first [4] (proven by [8])
  - Given every item is done, when the run starts, then it says so and builds nothing [4] (proven by [9])
  - Must never: a task is picked while a task it depends on is open [4] (proven by [8])
  - Must never: a dependency on a task that does not exist, or a cycle, is built through [4] (proven by [10])
- Example: tasks 1 and 2 are ticked and task 4 depends on 3; /build-work builds task 3, then task 4.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/build-work/reference/ice.md:30-31
- [2] code: garura:core/components/commands/build-work/SKILL.md:6
- [3] code: garura:core/components/commands/build-work/SKILL.md:27-30
- [4] code: garura:core/components/commands/build-work/scripts/next_task.py:11-39
- [5] test: garura:core/components/commands/build-work/scripts/test_next_task.py:201-210
- [6] document: answers-c5-2026-12-17.md:2
- [7] test: garura:core/components/commands/build-work/scripts/test_next_task.py:91-98
- [8] test: garura:core/components/commands/build-work/scripts/test_next_task.py:107-112
- [9] test: garura:core/components/commands/build-work/scripts/test_next_task.py:139-145
- [10] test: garura:core/components/commands/build-work/scripts/test_next_task.py:181-194

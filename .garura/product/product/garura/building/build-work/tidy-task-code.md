# Feature: Tidy the code of a task

Serves: bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
Once the task's tests pass, the builder tidies the code it wrote without changing what it does, and the tests run again, so tidying is a step of each task and no command of its own.

## Context
- Who: the builder [1].
- Depends on: none.
- Read first: Build the code from what still fails.
- Out of scope: tidying code no task touched.

## Expectation
- What the person sees and enters: nothing, unless a test stays red [1].
- When it is refused:
  - End the task > not green
- What the product keeps: the green result after the tidy [1] [2].
- What it sends: nothing.
- Rules:
  - With a separate writer, the builder tidies with the last result and "tidy the code of this task without changing what it does", then green runs once more [1].
  - A tidy that turns a test red goes back once to be undone; still red, the run stops and asks [1].
  - With one builder, the tidy is part of its build [1].
  - The command that tidied code on its own was dropped; tidying is this step [3] [4].
- Acceptance criteria:
  - Given the tests pass after the tidy, when green runs again, then it passes [1] (proven by [5])
  - Given the tidy turned a test red, when the task ends, then nothing is committed [6] (proven by [7])
  - Must never: the tidy changes a test at light [8] (proven by [9])
  - Must never: a task is committed with a test red after its tidy [6] (proven by [7])
- Example: the builder joins two copies of the slot check into one; the tests still pass, and the task ends.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:100-102
- [2] code: garura:core/components/commands/build-work/scripts/run_checks.py:426-442
- [3] document: garura:docs/adr/071-the-refactor-work-play-is-dropped-refactoring-is-the-tidy-step-of-build-work-and-fix-work.md:1
- [4] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:24-27
- [5] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:181-187
- [6] code: garura:core/components/commands/build-work/scripts/task_step.py:153-154
- [7] test: garura:core/components/commands/build-work/scripts/test_task_step.py:132-143
- [8] code: garura:core/components/commands/build-work/scripts/run_checks.py:438-441
- [9] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:109-123

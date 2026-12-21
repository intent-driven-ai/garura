# Feature: Show the task list with its ticks

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
The view lists each task and checkpoint with its tick, and names every place the task list and the plan disagree.

## Context
- Who: the product, a script, for the person who typed /view-work [1].
- Depends on: none.
- Read first: Pick the issue the view shows.
- Out of scope: ticking a task, which the build does.

## Expectation
- What the person sees and enters: "Tasks: 1 done, 1 open.", then each task and checkpoint, marked done or open; "Tasks: no plan yet." with none [2].
- When it is refused:
  - Join the task list with the plan > they disagree
- What the product keeps: nothing [3].
- What it sends: nothing.
- Rules:
  - Only the task list says what is done; a box inside a plan's block is what to check, never a tick [3] [4] (proven by [5]).
  - The two files are joined by task number, and checkpoints by their place [6] (proven by [7]).
  - Each disagreement prints as a note: a task in one file only, another title, another order, a task twice, a line in another style [8] [9] (proven by [10] [11] [12]).
  - With no plan, only the task list is read [9] (proven by [13]).
- Acceptance criteria:
  - Given a task list with task 1 ticked and task 2 open, when viewed, then "Tasks: 1 done, 1 open." [2] (proven by [14])
  - Given task 3 in the task list and not in the plan, when viewed, then a note names task 3 [9] (proven by [12])
  - Must never: a box ticked inside a plan's block counts as done [3] (proven by [5])
  - Must never: a line in another style is dropped without a word [8] (proven by [10])
- Example: #42 ticks task 1, and its plan has no block for task 3; the view shows "Tasks: 1 done, 2 open." and a note naming task 3.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/view-work/SKILL.md:33-35
- [2] code: garura:core/components/commands/view-work/scripts/view.py:441-446
- [3] code: garura:core/components/commands/_shared/tasks.py:25-37
- [4] code: garura:core/components/commands/view-work/scripts/view.py:115-121
- [5] test: garura:core/components/commands/view-work/scripts/test_view.py:214-217
- [6] code: garura:core/components/commands/_shared/tasks.py:39-41
- [7] test: garura:core/components/commands/_shared/test_tasks.py:131-136
- [8] code: garura:core/components/commands/_shared/tasks.py:130-138
- [9] code: garura:core/components/commands/_shared/tasks.py:210-240
- [10] test: garura:core/components/commands/_shared/test_tasks.py:94-102
- [11] test: garura:core/components/commands/_shared/test_tasks.py:138-152
- [12] test: garura:core/components/commands/view-work/scripts/test_view.py:219-221
- [13] test: garura:core/components/commands/_shared/test_tasks.py:154-158
- [14] test: garura:core/components/commands/view-work/scripts/test_view.py:288-306

# Feature: Keep each task small

Serves: bi-9   ·   Stage: confirmed - 2026-12-21

## Intent
Each task is small enough to make, test and check in one focused session, with a check that says how it is proven, and the plan stays lean at about one task per feature, so a builder never gets a piece it cannot finish.

## Context
- Who: the delivery lead plans; the product checks the plan [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the order of the tasks, its own feature.

## Expectation
- What the person sees and enters: nothing while it passes [1].
- When it is refused:
  - Shape the work > the plan still fails its check
- What the product keeps: each task's size, XS, S, M or L, and its check, at least one box to tick [2].
- What it sends: nothing.
- Rules:
  - An XL task, a title with "and" or "&", a task with no check, a task missing one of its parts, a task with more than three criteria, or one covering more than three ids of different features fails [2].
  - A task block is about 110 words, the set-up task left out: a warning over it, an error over 1.25 times it [2].
  - Warnings, which never stop the run: an L task; a task touching more than five files; over twice as many tasks as features; two XS tasks sharing a file, "join them"; see D8, D9, D10, D11, D12 [2] [9].
- Acceptance criteria:
  - Given an XL task, when the check runs, then it fails; given an L task, it warns [2] (proven by [3])
  - Given a task with no check, when the check runs, then it fails [2] (proven by [4])
  - Given more than twice as many tasks as features, when the check runs, then it warns [2] (proven by [5])
  - Given a task block over 1.25 times its word limit, when the check runs, then it fails [2] (proven by [6])
  - Must never: a task title holds "and" [2] (proven by [7])
  - Must never: a task covers more than three ids of different features [2] (proven by [8])
- Example: "Book and cancel a visit" fails; it becomes "Book a visit" and "Cancel a visit".

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:63-72
- [2] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:267-330
- [3] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:332-337
- [4] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:353-356
- [5] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:593-606
- [6] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:509-520
- [7] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:338-341
- [8] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:346-352
- [9] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:599

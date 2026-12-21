# Feature: Commit the work left uncommitted

Serves: bi-20, bi-12   ·   Stage: confirmed - 2026-12-21

## Intent
Every file of the work not yet committed goes into a commit of its kind before the review, so nothing stays behind and each task can still be taken back alone.

## Context
- Who: the product, a script, as a run of /merge-work starts [1].
- Depends on: none.
- Read first: bi-20.
- Out of scope: a file nobody can place.

## Expectation
- What the person sees and enters: nothing when all is committed; else the commits made [1].
- When it is refused:
  - Commit the work left > on the base
  - Commit the work left > a secret
  - Commit the work left > not clean
- What the product keeps: each file left, as DATA.md names it; one commit for each group [2].
- What it sends: nothing; it pushes nothing [3].
- Rules:
  - A file is the work's when the plan names it, the branch changed it, it tests either, or it is the model, the screens, the design, the issue's plan, the changelog or the issue's records [2] (proven by [4]).
  - Groups land in order: documents, plan, each task's code and tests named after the task, records [5] (proven by [6]).
  - Only each group's files are staged, with no attribution [3] (proven by [6]).
  - A run's own working files are never committed [7].
- Acceptance criteria:
  - Given nothing uncommitted, when the run starts, then nothing is said [1] (proven by [8])
  - Given a changed file the plan names for task 2, when committed, then it is in task 2's commit [2] (proven by [4])
  - Given the plan and a product page changed, when committed, then they are two commits [5] (proven by [6])
  - Must never: a file nobody placed is committed without the person's word [9] (proven by [10])
  - Must never: uncommitted files on the base are committed [11] (proven by [12])
- Example: on #42's branch a test for task 3 and the changelog are left; they become "feat: task 3, ... (#42)" and a "docs:" commit.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/merge-work/SKILL.md:27-36
- [2] code: garura:core/components/commands/merge-work/scripts/left_behind.py:12-22
- [3] code: garura:core/components/commands/merge-work/scripts/left_behind.py:33-37
- [4] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:75-87
- [5] code: garura:core/components/commands/merge-work/scripts/left_behind.py:318-330
- [6] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:239-250
- [7] code: garura:core/components/commands/merge-work/scripts/left_behind.py:67-70
- [8] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:71-74
- [9] code: garura:core/components/commands/merge-work/reference/left-behind.md:7-18
- [10] test: garura:core/components/commands/merge-work/scripts/test_run_manifest.py:43-52
- [11] code: garura:core/components/commands/merge-work/scripts/left_behind.py:156-158
- [12] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:147-162

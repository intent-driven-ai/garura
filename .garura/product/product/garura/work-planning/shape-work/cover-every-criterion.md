# Feature: Cover every promised line with a task

Serves: bi-41   ·   Stage: confirmed - 2026-12-21

## Intent
Every acceptance criterion and "Must never" line of each planned feature is covered by some task, and no task changes what no feature asks for, so nothing promised is left unbuilt and nothing unasked is built.

## Context
- Who: the delivery lead plans; the product checks the plan each time it is handed in [1] [2].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: how large each task is, and its order: their own features.

## Expectation
- What the person sees and enters: nothing while it passes [1].
- When it is refused:
  - Shape the work > the plan still fails its check
- What the product keeps: each task's Covers line: the ids it covers, or "setup" [3].
- What it sends: nothing.
- Rules:
  - The n-th acceptance criterion of a feature page is <feature-id>/criterion-<n>, the n-th "Must never" line <feature-id>/never-<n>, both counted from 1 [3].
  - The plan's Features line limits what must be covered; a live feature left off it is named as not planned here, a warning; with no Features line every live feature is planned [4].
  - A superseded or dropped feature is never planned [4].
  - A task that only tests what earlier tasks built fails: that check belongs to the checkpoint after them [5].
- Acceptance criteria:
  - Given a complete plan, when the check runs, then it passes [3] (proven by [6])
  - Given a criterion no task covers, when the check runs, then it fails and names it [5] (proven by [7])
  - Given a Features line, when the check runs, then only those features must be covered [4] (proven by [8])
  - Must never: a task covers an id no live feature page has [5] (proven by [9])
  - Must never: a superseded feature is planned [4] (proven by [10])
- Example: the clinic's booking feature has three criteria and two "Must never" lines; task 2 covers two of them, task 3 the other three.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/shape-work/SKILL.md:65-74
- [2] code: garura:core/components/commands/shape-work/reference/run.yaml:7-25
- [3] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:119-176
- [4] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:603-615
- [5] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:272-338
- [6] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:285-290
- [7] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:300-307
- [8] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:317-327
- [9] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:308-316
- [10] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:328-332

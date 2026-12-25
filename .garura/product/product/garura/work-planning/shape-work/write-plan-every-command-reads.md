# Feature: Write the plan in the shape every command reads

Serves: bi-9   ·   Stage: proposed

## Intent
The plan and the task list have one shape every later command reads alike, so all see the same tasks in the same order.

## Context
- Who: the delivery lead writes them; later commands read and tick them [1] [2].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: what tasks cover, their size and order.

## Expectation
- What the person sees and enters: links to the plan and the task list on the last page [3].
- When it is refused:
  - Shape the work > the plan still fails its check
- What the product keeps: the plan, and the task list [2].
- What it sends: nothing.
- Rules:
  - The plan starts with "Source spec:" naming the product model, and "Issue: #<n>" [4].
  - It holds an overview, decisions, a dependency graph, risks, open questions, and a block per task and checkpoint in build order [4].
  - The task list holds one line per task and checkpoint, once, in the same order; each disagreement is named [2] [4].
  - With several code repositories set, each task and checkpoint names the one it works in [11] (fn-split-work-by-repository).
  - A later command ticks one line and nothing else [2].
- Acceptance criteria:
  - Given a plan without its two first lines, when the check runs, then it fails [4] (proven by [5])
  - Given a plan without one of its parts, when the check runs, then it fails [4] (proven by [6])
  - Given a task list that does not match the plan's blocks, when the check runs, then it fails [4] (proven by [7] [8])
  - Given an open task, when a later command ticks it, then only its line changes [2] (proven by [9])
  - Must never: a line ticked already is ticked again [2] (proven by [9])
  - Must never: a line written in another style is dropped without a word [2] (proven by [10])
- Example: the clinic's plan holds three tasks and two checkpoints; the task list, the same five lines.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:15-16
- [2] code: garura:core/components/commands/_shared/tasks.py:1-50
- [3] code: garura:core/components/commands/shape-work/SKILL.md:92-99
- [4] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:546-590
- [5] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:436-441
- [6] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:442-446
- [7] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:421-427
- [8] test: garura:core/components/commands/_shared/test_tasks.py:131-153
- [9] test: garura:core/components/commands/_shared/test_tasks.py:206-222
- [10] test: garura:core/components/commands/_shared/test_tasks.py:94-99
- [11] person: statement-2026-12-25.md:7

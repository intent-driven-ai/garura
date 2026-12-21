# Feature: Never overwrite an open plan of other work

Serves: bi-9   ·   Stage: confirmed - 2026-12-21

## Intent
Before anything is planned, the run looks at the plan already in the issue's folder, so a plan of other work that still has open tasks is never overwritten, and the same issue's plan is planned again in place.

## Context
- Who: the product, on its own; the tech lead or developer decides how to go on when it stops [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: finishing or dropping the other plan, which the person does.

## Expectation
- What the person sees and enters: when it stops, which issue the open plan belongs to and how many of its tasks and checkpoints are open, with three ways on: finish it first, drop it on purpose, or put this plan elsewhere [1].
- When it is refused:
  - Plan the tasks > an open plan of other work
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - The open work is the unticked lines of the task list; with no task list, every task of the plan [2].
  - A plan of the same issue is planned again in place, and ticked tasks stay ticked [1] [2].
- Acceptance criteria:
  - Given an open plan of other work, when the run checks, then it stops and asks [2] (proven by [3])
  - Given the same issue's plan, when the run checks, then it plans again in place [2] (proven by [4])
  - Given no plan, or one with every line ticked, when the run checks, then it goes on [2] (proven by [5])
  - Must never: the open plan's files are deleted, overwritten or renamed by the run [1] (not proven by a test)
  - Must never: a ticked line of the same issue's task list is unticked [1] (not proven by a test)
- Example: issue #12 still has three open tasks when /shape-work starts on #13; the run stops and names #12 with its three open tasks.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:54-61
- [2] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:525-543
- [3] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:528-534
- [4] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:535-537
- [5] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:538-548

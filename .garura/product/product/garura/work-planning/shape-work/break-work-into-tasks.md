# Feature: Break the work into small tasks

Serves: bi-41   ·   Stage: confirmed - 2026-12-28

## Intent
The planned features become small tasks, about one for each feature, in an order a builder can follow, riskiest first, which together cover every promised line and nothing nobody asked for, in one shape every later command reads alike [1] [5] [44].

## Context
- Who: the delivery lead writes the plan and the task list; the product checks them each time they are handed in [2] [3]; later commands read and tick them [4] [5]. The tech lead or developer decides how to go on when an open plan stops the run [6].
- Depends on: none.
- Read first: bi-41; the capability's rules.
- Out of scope: finishing or dropping another plan, which the person does; building the tasks, which the next command does.

## Expectation
- What the person sees and enters:
  - Nothing while the plan passes [2]; links to the plan and the task list on the last page [7].
  - When an open plan of other work stops the run, which issue it belongs to and how many of its tasks and checkpoints are open, with three ways on: finish it first, drop it on purpose, or put this plan elsewhere [6].
- When it is refused:
  - Plan the tasks > an open plan of other work
  - Shape the work > the plan still fails its check
- What the product keeps:
  - The plan, and the task list [5].
  - For each task: its number; its Covers line, the ids it covers or "setup" [8]; its size, XS, S, M or L, and its check, at least one box to tick [9]; what it depends on, and its risk (high, medium or low) with why; and the checkpoints between tasks [10].
  - R15, approved and not built yet: each task's estimated hours [11].
- What it sends: nothing.
- Rules:

  **A plan that is there already**
  - The open work is the unticked lines of the task list; with no task list, every task of the plan [12].
  - A plan of the same issue is planned again in place, and ticked tasks stay ticked [6] [12].

  **What the tasks cover**
  - The n-th acceptance criterion of a feature page is <feature-id>/criterion-<n>, the n-th "Must never" line <feature-id>/never-<n>, both counted from 1 [8].
  - The plan's Features line limits what must be covered; a live feature left off it is named as not planned here, a warning; with no Features line every live feature is planned [13].
  - A superseded or dropped feature is never planned [13].
  - A task that only tests what earlier tasks built fails: that check belongs to the checkpoint after them [14].

  **How large a task is**
  - An XL task, a title with "and" or "&", a task with no check, a task missing one of its parts, a task with more than three criteria, or one covering more than three ids of different features fails [9].
  - A task has no limit of words: the check neither fails nor warns about a long one [15].
  - Warnings, which never stop the run: an L task; a task touching more than five files; over twice as many tasks as features; two XS tasks sharing a file, "join them"; see D8, D9, D10, D11, D12 [16] [17].

  **Splitting until each task is an execution unit**
  - R15, approved and not built yet: An execution unit is size M or smaller (at most five files), about two hours of agent work or less, with no "and" in its title, at most three acceptance criteria and one part only [11].
  - R15, approved and not built yet: Any one reason splits a task: a two-file task of more than two hours is split [11].
  - R15, approved and not built yet: An L task is refused, as an XL task is [11].
  - R15, approved and not built yet: The size letter is checked against the files listed [11].
  - R15, approved and not built yet: The check refuses, never warns, and the splitting goes on until every task is one [11].

  **The order of the tasks**
  - Tasks are numbered 1, 2, 3 in order, and a task depends only on tasks that exist and come before it, with no cycle [10].
  - A riskier task never comes after a less risky one it does not depend on [10].
  - A checkpoint follows every three tasks at most, and the last task [10].
  - When the quality bar lists tools under "To set up", task 1 covers "setup" and names each one [10].

  **The shape of the plan and the task list**
  - The plan starts with "Source spec:" naming the product model, and "Issue: #<n>" [18].
  - It holds an overview, decisions, a dependency graph, risks, open questions, and a block per task and checkpoint in build order [18].
  - The task list holds one line per task and checkpoint, once, in the same order; each disagreement is named [5] [18].
  - With several code repositories set, each task and checkpoint names the one it works in [19] (fn-finish-issue-in-every-repository).
  - A later command ticks one line and nothing else [5].
- Acceptance criteria:

  **A plan that is there already**
  - Given an open plan of other work, when the run checks, then it stops and asks [12] (proven by [20])
  - Given the same issue's plan, when the run checks, then it plans again in place [12] (proven by [21])
  - Given no plan, or one with every line ticked, when the run checks, then it goes on [12] (proven by [22])
  - Must never: the open plan's files are deleted, overwritten or renamed by the run [6] (not proven by a test)
  - Must never: a ticked line of the same issue's task list is unticked [6] (not proven by a test)

  **What the tasks cover**
  - Given a complete plan, when the check runs, then it passes [8] (proven by [23])
  - Given a criterion no task covers, when the check runs, then it fails and names it [14] (proven by [24])
  - Given a Features line, when the check runs, then only those features must be covered [13] (proven by [25])
  - Must never: a task covers an id no live feature page has [14] (proven by [26])
  - Must never: a superseded feature is planned [13] (proven by [27])

  **How large a task is**
  - Given an XL task, when the check runs, then it fails; given an L task, it warns [16] (not proven by a test of today)
  - Given a task with no check, when the check runs, then it fails [9] (proven by [28])
  - Given more than twice as many tasks as features, when the check runs, then it warns [9] (proven by [29])
  - Must never: a task title holds "and" [9] (proven by [30])
  - Must never: a task covers more than three ids of different features [9] (proven by [31])

  **Splitting until each task is an execution unit**
  - R15, approved and not built yet: Given an L task, when the plan is checked, then it is refused [11] (not proven by a test)
  - R15, approved and not built yet: Given a two-file task of three hours, when the plan is checked, then it is refused [11] (not proven by a test)
  - R15, approved and not built yet: Given an S task listing four files, when the plan is checked, then it is refused [11] (not proven by a test)
  - Must never: R15, approved and not built yet: a task with no estimated hours passes [11] (not proven by a test)
  - Must never: R15, approved and not built yet: a task over a limit passes with a warning only [11] (not proven by a test)

  **The order of the tasks**
  - Given a dependency cycle, when the check runs, then it fails [10] (proven by [32])
  - Given a high-risk task after a low-risk one it does not depend on, when the check runs, then it fails [10] (proven by [33])
  - Given a riskier task that depends on the one before it, when the check runs, then it passes [10] (proven by [34])
  - Given tools to set up, when task 1 does not name them, then the check fails [10] (proven by [35])
  - Must never: four tasks follow one another with no checkpoint [10] (proven by [36])
  - Must never: the last task has no checkpoint after it [10] (proven by [37])

  **The shape of the plan and the task list**
  - Given a plan without its two first lines, when the check runs, then it fails [18] (proven by [38])
  - Given a plan without one of its parts, when the check runs, then it fails [18] (proven by [39])
  - Given a task list that does not match the plan's blocks, when the check runs, then it fails [18] (proven by [40] [41])
  - Given an open task, when a later command ticks it, then only its line changes [5] (proven by [42])
  - Must never: a line ticked already is ticked again [5] (proven by [42])
  - Must never: a line written in another style is dropped without a word [5] (proven by [43])
- Example: storing the clinic's opening hours comes first, the uncertain reminder by text second, booking third, then a checkpoint. "Book and cancel a visit" fails and becomes "Book a visit" and "Cancel a visit". Booking has three criteria and two "Must never" lines; one task covers two of them and the next the other three.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:8
- [2] code: garura:core/components/commands/shape-work/SKILL.md:65-74
- [3] code: garura:core/components/commands/shape-work/reference/run.yaml:7-25
- [4] code: garura:core/components/commands/shape-work/SKILL.md:15-16
- [5] code: garura:core/components/commands/_shared/tasks.py:1-51
- [6] code: garura:core/components/commands/shape-work/SKILL.md:56-63
- [7] code: garura:core/components/commands/shape-work/SKILL.md:94-101
- [8] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:119-176
- [9] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:272-352
- [10] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:354-395
- [11] person: answers-c4-c5-2026-12-17.md:1
- [12] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:563-581
- [13] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:603-615
- [14] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:272-338
- [15] person: statement-2026-12-28.md:4
- [16] history: garura:2c76a8c12f72305da4a7c860f47f53089bc6295c:core/components/commands/shape-work/scripts/check_task_plan.py:267-330
- [17] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:638
- [18] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:584-629
- [19] person: statement-2026-12-25.md:7
- [20] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:560-566
- [21] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:567-569
- [22] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:570-580
- [23] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:285-290
- [24] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:300-307
- [25] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:317-327
- [26] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:308-316
- [27] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:328-332
- [28] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:387-390
- [29] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:625-638
- [30] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:372-375
- [31] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:380-386
- [32] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:401-407
- [33] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:412-421
- [34] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:422-431
- [35] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:446-453
- [36] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:432-441
- [37] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:442-445
- [38] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:470-475
- [39] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:476-480
- [40] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:455-461
- [41] test: garura:core/components/commands/_shared/test_tasks.py:131-153
- [42] test: garura:core/components/commands/_shared/test_tasks.py:206-218
- [43] test: garura:core/components/commands/_shared/test_tasks.py:94-99
- [44] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:46-50

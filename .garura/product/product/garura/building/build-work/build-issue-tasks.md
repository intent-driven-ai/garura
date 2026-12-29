# Feature: Build the issue's tasks one at a time, one commit each

Serves: bi-42   ·   Stage: confirmed - 2026-12-28

## Intent
One run builds the tasks /shape-work made for the current branch's issue in dependency order, with no stop for the person between tasks, and ends each in a commit of its own files that can be reverted on its own [1] [2] [3].

## Context
- Who: a developer or tech lead types /build-work, on the issue's branch or naming the issue [4] [3] [5]; the product picks and ends each task [6]; the builder sets up a set-up task [7]; an agent that finds a task unclear hands it back, and the command asks [8] [9].
- Depends on: none.
- Read first: bi-42; the capability's rules; the plan and the task list of the issue; Get a yes before risky work.
- Out of scope: how a task's tests and code are written; code repositories (fn-finish-issue-in-every-repository); pushing, and the run record's commit; work someone else left in the tree; writing or running the hidden eval; what comes after abandoned work.

## Expectation
- What the person sees and enters:
  - They give the product, the issue and the depth, each optional [10]. They see the issue's tasks in their order [11], then the task it builds, or that every task is done and /merge-work comes next [12]. After a stop, a run says the task it goes on with [13].
  - With the stop on, the run first waits for an explicit yes on one page of the tasks, the risky ones and the depth; else it starts at once [14] [15].
  - For an unclear task: which task, what happened, what was tried, and each choice with a proposed answer and its basis; they answer [16].
  - For each task the commit, and what was left out and why [6]. A set-up task is built without asking [17].
  - R12, approved and not built yet: that the work is abandoned, when a feature it builds changed; the person who changes a feature or the design sees it [18] [2].
- When it is refused:
  - Build the issue's tasks > no task list
  - Build the issue's tasks > the files disagree
  - Build the issue's tasks > nothing can start
  - Build the issue's tasks > changes nobody committed
  - Check the code > no test command
  - End the task > no red
  - End the task > not green
  - End the task > weakened bar
  - End the task > unplanned file
  - End the task > mixed file
  - End the task > only its tick
  - End the task > a secret
  - End the task > git refuses
- What the product keeps:
  - When the stop is on, the person's yes, their words as typed, who and when [14] [19].
  - The start of the task [20]; the task's commit and its tick, written when the task ends [21] [22]; a set-up task's Check lines as the plan gives them [23].
  - Each question in the issue's questions before it is shown [16].
  - R11, approved and not built yet: the usage guide, which the builder writes with the build so that the hidden eval reaches the work without the builder ever seeing the eval [24] [25]: the kind of surface, how to reach it, and the steps a person takes there for each built feature, with the real names of what the build made [26].
  - R12, approved and not built yet: the work of the issue, abandoned when a feature it builds changes after its build started; the updated tests and eval after a design change [2].
- What it sends: nothing.
- Rules:

  **Which task comes next**
  - A task's dependencies come from its plan block; a checkpoint depends on every task above it [22].
  - A line of the task list with no task number is a note: it is listed and never built [22].
  - Each place the plan and the task list disagree is named, and nothing is built until it is fixed [22] (proven by [27]).
  - A typed issue is built on this branch, D13 [28].
  - After each commit the next task begins; only a task that needs a decision or is risky stops [3] [15] [29].

  **A task that is not clear**
  - An agent that needs an answer writes its handoff first [9] (proven by [30]).
  - The answer reaches the agent as data, never the chat [9] (proven by [31]).
  - The task stays unticked and uncommitted [16].

  **A set-up task**
  - It needs no red or green result [32] (proven by [33]).
  - Covering no criterion is no reason to ask [23].
  - It may end with nothing but its tick to commit [34].

  **Ending a task**
  - Its files: each changed since the task began and not before; the run records and other plan files stay out, with why [35].
  - A new file the plan does not name, and no test of a named one, goes in only when the command says this task made it [6] [21].
  - The message is a conventional one with no trailer; "Issue: #<n>" is added [21].
  - When git refuses, the tick is taken back [21] (proven by [36]).

  **Going on after a stop**
  - Begun again and not ended, with no new commit, the start is kept; after a new commit, only the files changed both then and now stay older work [20].
  - An ended task opened again starts anew [20] (proven by [37]).
  - An earlier run's yes to a risky task counts only as Get a yes before risky work says [38].

  **The usage guide the hidden eval reaches the work by**
  - R11, approved and not built yet: One guide for each slice of work; each built part adds its own part, and a part already there changes only when what it describes changed [39] [40].
  - R11, approved and not built yet: The guide says how to use the work, never whether it works: no test result and no expected result [40].
  - R11, approved and not built yet: The builder never reads the eval while it writes the guide [41] [40].
  - R11: Today nothing writes a usage guide [42].

  **Holding a feature fixed once its build has started**
  - R12, approved and not built yet: A feature the work builds is fixed from the start of its build; changing it abandons the work [2].
  - R12, approved and not built yet: When the design changes, the tests are updated first and a new or changed test is seen to fail, then the code changes until every test passes again [2] [43] [44].
  - R12, approved and not built yet: When the design changes, the hidden eval is updated too [2]. Today the hidden eval never changes a scenario that is there [45].
  - R12, approved and not built yet: Only what the change touches changes [46].
- Acceptance criteria:

  **Which task comes next**
  - Given open tasks, when the next task is picked, then exactly one task is given [22] (proven by [47])
  - Given task 3 depends on task 4, when the next task is picked, then task 4 comes first [22] (proven by [48])
  - Given every item is done, when the run starts, then it says so and builds nothing [22] (proven by [49])
  - Must never: a task is picked while a task it depends on is open [22] (proven by [48])
  - Must never: a dependency on a task that does not exist, or a cycle, is built through [22] (proven by [50])
  - Given a change outside the plan's folder, when the run starts, then it stops and names the files [51] (proven by [52])
  - Given a clean tree, when the run starts, then it lists the issue's tasks in dependency order [51] (proven by [53])
  - Given task 3 is committed, when it ends, then the issue's next task begins, with no stop [3] [29] (proven by [54])
  - Must never: the run builds a task of an issue other than the branch's or the one typed [3] [5]
  - Must never: the run starts with uncommitted changes outside the plan's folder [51] (proven by [55])
  - Must never: an agent of one task is woken for the next one [56] (proven by [57])

  **A task that is not clear**
  - Given an agent that needs an answer, when it hands in, then its handoff is written and the command asks [9] (proven by [30])
  - Given the answer, when the agent goes on, then it gets the answer as data [9] (proven by [31])
  - Must never: a task with an open question is ticked [16] (not proven by a test)
  - Must never: the chat with the person reaches an agent [9] (proven by [31])

  **A set-up task**
  - Given a set-up task, when it is picked, then its own Check lines come with it [23] (proven by [58])
  - Given a set-up task with no test results, when it ends, then it is committed [32] (proven by [33])
  - Must never: a set-up task is stopped for covering no criterion [23] (not proven by a test)
  - Must never: a set-up task ends while the guard finds a weakened bar [59] (not proven by a test)

  **Ending a task**
  - Given a finished task, when it ends, then one commit holds its files and tick [21] (proven by [54])
  - Given a new file the plan does not name, when it ends, then it stops and names the file [21] (proven by [60])
  - Given a task with only its tick to commit, when it ends, then it does not end [21] (proven by [61])
  - Must never: a commit holds a file changed before the task began [35] (proven by [62])
  - Must never: a file that looks like a secret is committed or shown [21] (proven by [63])

  **Going on after a stop**
  - Given tasks 1 and 2 are ticked, when the run starts, then it begins task 3 [64] (proven by [65])
  - Given task 3 begun again after a stop, when it ends, then its half-done files are committed as its own [20] (proven by [66])
  - Given a finished task opened again, when it begins, then its start is recorded anew [20] (proven by [37])
  - Must never: a new run starts from the first task when some are ticked [64] (proven by [65])

  **The usage guide the hidden eval reaches the work by**
  - R11, approved and not built yet: Given work on a command line with two features built, when the guide is written, then it names the command, how a person runs it and the steps for each feature [26] (not proven by a test)
  - R11, approved and not built yet: Given a third feature built later, when the guide is updated, then its part is added and the parts already there are unchanged [40] (not proven by a test)
  - Must never: R11, approved and not built yet: the builder reads the eval while it writes the guide [41] (not proven by a test)
  - Must never: R11, approved and not built yet: the guide holds a test result or an expected result [40] (not proven by a test)

  **Holding a feature fixed once its build has started**
  - R12, approved and not built yet: Given a build has started, when a feature it builds changes, then the work is abandoned and nothing more of it is built [2] (not proven by a test)
  - R12, approved and not built yet: Given a design update that renames what a test calls, when it is applied, then the test is updated and seen to fail before the code changes [2] [44] (not proven by a test)
  - R12, approved and not built yet: Given a design update, when it is applied, then the hidden eval of each feature it touches is updated [2] (not proven by a test)
  - Must never: R12, approved and not built yet: a build goes on after a feature it builds changed [2] (not proven by a test)
  - Must never: R12, approved and not built yet: the code changes for a design update before its tests were updated and seen to fail [44] (not proven by a test)
- Example: tasks 1 and 2 are ticked and task 4 depends on 3, so /build-work builds task 3, then task 4. The booking page and the design disagree on how long a visit lasts, so the run stops on task 3 and asks; the next run goes on with task 3, and its commit holds the booking code, its test and the tick, and leaves out a note someone was editing.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:9
- [2] person: answers-c5-2026-12-17.md:1
- [3] person: answers-c5-2026-12-17.md:2
- [4] document: garura:core/components/commands/build-work/reference/ice.md:29-30
- [5] code: garura:core/components/commands/build-work/SKILL.md:22-24
- [6] code: garura:core/components/commands/build-work/SKILL.md:104-112
- [7] code: garura:core/components/commands/build-work/SKILL.md:80
- [8] code: garura:core/components/commands/build-work/SKILL.md:73-75
- [9] code: garura:core/components/commands/build-work/SKILL.md:48-56
- [10] code: garura:core/components/commands/build-work/SKILL.md:6
- [11] code: garura:core/components/commands/build-work/scripts/task_step.py:387-391
- [12] code: garura:core/components/commands/build-work/SKILL.md:27-30
- [13] code: garura:core/components/commands/build-work/SKILL.md:27-28
- [14] code: garura:core/components/commands/build-work/SKILL.md:34-38
- [15] code: garura:core/config.yaml:154-161
- [16] code: garura:core/components/commands/build-work/SKILL.md:125-129
- [17] document: garura:core/components/commands/build-work/reference/ice.md:52
- [18] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:26
- [19] document: garura:core/components/commands/build-work/reference/ice.md:53
- [20] code: garura:core/components/commands/build-work/scripts/task_step.py:151-163
- [21] code: garura:core/components/commands/build-work/scripts/task_step.py:14-36
- [22] code: garura:core/components/commands/build-work/scripts/next_task.py:11-39
- [23] code: garura:core/components/commands/build-work/scripts/next_task.py:30-33
- [24] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:25
- [25] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:4-5
- [26] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:7-10
- [27] test: garura:core/components/commands/build-work/scripts/test_next_task.py:201-210
- [28] code: garura:core/components/commands/_shared/places.py:109-117
- [29] code: garura:core/components/commands/build-work/scripts/task_step.py:274
- [30] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:220-236
- [31] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:237-243
- [32] code: garura:core/components/commands/build-work/scripts/task_step.py:179-182
- [33] test: garura:core/components/commands/build-work/scripts/test_task_step.py:327-333
- [34] code: garura:core/components/commands/build-work/scripts/task_step.py:237-238
- [35] code: garura:core/components/commands/build-work/scripts/stage_task.py:18-25
- [36] test: garura:core/components/commands/build-work/scripts/test_task_step.py:318-326
- [37] test: garura:core/components/commands/build-work/scripts/test_task_step.py:205-216
- [38] person: statement-2026-12-25-approved-risk.md:6-9, 16-17
- [39] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:11-12
- [40] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:25-29
- [41] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:13
- [42] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:16
- [43] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-update-tests-and-code/feature.md:4-6
- [44] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-update-tests-and-code/feature.md:31-33
- [45] code: garura:core/components/skills/author-hidden-eval/SKILL.md:118
- [46] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-update-tests-and-code/feature.md:34
- [47] test: garura:core/components/commands/build-work/scripts/test_next_task.py:91-98
- [48] test: garura:core/components/commands/build-work/scripts/test_next_task.py:107-112
- [49] test: garura:core/components/commands/build-work/scripts/test_next_task.py:139-145
- [50] test: garura:core/components/commands/build-work/scripts/test_next_task.py:181-194
- [51] code: garura:core/components/commands/build-work/scripts/task_step.py:376-385
- [52] test: garura:core/components/commands/build-work/scripts/test_task_step.py:105-112
- [53] test: garura:core/components/commands/build-work/scripts/test_next_task.py:99-106
- [54] test: garura:core/components/commands/build-work/scripts/test_task_step.py:113-127
- [55] test: garura:core/components/commands/build-work/scripts/test_stage_task.py:55-64
- [56] code: garura:core/components/commands/build-work/scripts/task_step.py:280-284
- [57] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:199-211
- [58] test: garura:core/components/commands/build-work/scripts/test_next_task.py:155-176
- [59] code: garura:core/components/commands/build-work/scripts/task_step.py:263
- [60] test: garura:core/components/commands/build-work/scripts/test_task_step.py:175-190
- [61] test: garura:core/components/commands/build-work/scripts/test_task_step.py:217-225
- [62] test: garura:core/components/commands/build-work/scripts/test_stage_task.py:85-93
- [63] test: garura:core/components/commands/build-work/scripts/test_task_step.py:159-174
- [64] code: garura:core/components/commands/build-work/scripts/next_task.py:26-28
- [65] test: garura:core/components/commands/build-work/scripts/test_next_task.py:127-132
- [66] test: garura:core/components/commands/build-work/scripts/test_task_step.py:191-204

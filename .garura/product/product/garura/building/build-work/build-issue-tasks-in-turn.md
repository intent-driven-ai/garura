# Feature: Build the tasks of the branch's issue in turn

Serves: bi-9   ·   Stage: confirmed - 2026-12-21

## Intent
One run builds the tasks /shape-work made for the current branch's issue in dependency order, one commit each, with no stop for the person between tasks [1] [2].

## Context
- Who: a developer or tech lead types /build-work, on the issue's branch or naming the issue [2] [3].
- Depends on: none.
- Read first: the capability's rules; Pick the next open task.
- Out of scope: the steps of each task.

## Expectation
- What the person sees and enters: the issue's tasks in their order [4]. With the stop on, it first waits for an explicit yes on one page of the tasks, the risky ones and the depth; else it starts at once [5] [6].
- When it is refused:
  - Build the issue's tasks > changes nobody committed
- What the product keeps: when the stop is on, the person's yes, their words as typed, who and when [5] [7].
- What it sends: nothing.
- Rules:
  - A typed issue is built on this branch, D13 [16].
  - After each commit the next task begins; only a task that needs a decision or is risky stops [2] [6] [10].
- Acceptance criteria:
  - Given a change outside the plan's folder, when the run starts, then it stops and names the files [8] (proven by [9])
  - Given a clean tree, when the run starts, then it lists the issue's tasks in dependency order [8] (proven by [12])
  - Given task 3 is committed, when it ends, then the issue's next task begins, with no stop [2] [10] (proven by [13])
  - Must never: the run builds a task of an issue other than the branch's or the one typed [2] [3]
  - Must never: the run starts with uncommitted changes outside the plan's folder [8] (proven by [14])
  - Must never: an agent of one task is woken for the next one [11] (proven by [15])
- Example: tasks 3 to 5 of the branch's issue are open; /build-work builds them, one commit each.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: answers-c5-2026-12-17.md:1
- [2] document: answers-c5-2026-12-17.md:2
- [3] code: garura:core/components/commands/build-work/SKILL.md:22-24
- [4] code: garura:core/components/commands/build-work/scripts/task_step.py:292-295
- [5] code: garura:core/components/commands/build-work/SKILL.md:34-38
- [6] code: garura:core/config.yaml:116-123
- [7] document: garura:core/components/commands/build-work/reference/ice.md:54
- [8] code: garura:core/components/commands/build-work/scripts/task_step.py:286-290
- [9] test: garura:core/components/commands/build-work/scripts/test_task_step.py:102-109
- [10] code: garura:core/components/commands/build-work/scripts/task_step.py:235
- [11] code: garura:core/components/commands/build-work/scripts/task_step.py:238-242
- [12] test: garura:core/components/commands/build-work/scripts/test_next_task.py:99-106
- [13] test: garura:core/components/commands/build-work/scripts/test_task_step.py:110-124
- [14] test: garura:core/components/commands/build-work/scripts/test_stage_task.py:55-64
- [15] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:175-187
- [16] code: garura:core/components/commands/_shared/places.py:105-110

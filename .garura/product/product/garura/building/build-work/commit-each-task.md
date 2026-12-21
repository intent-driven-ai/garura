# Feature: End each task in a commit of its own

Serves: bi-12   ·   Stage: confirmed - 2026-12-21

## Intent
One call ends a task: it checks the proof, runs the guard, ticks the task and commits only its own files, so each task can be reverted on its own.

## Context
- Who: the product, when the builder is done [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: pushing, and the run record's commit.

## Expectation
- What the person sees and enters: the commit, and what was left out and why [1].
- When it is refused:
  - End the task > no red
  - End the task > not green
  - End the task > unplanned file
  - End the task > mixed file
  - End the task > only its tick
  - End the task > a secret
  - End the task > git refuses
- What the product keeps: the task's commit and its tick [2].
- What it sends: nothing.
- Rules:
  - Its files: each changed since the task began and not before; the run records and other plan files stay out, with why [3].
  - A new file the plan does not name, and no test of a named one, goes in only when the command says this task made it [1] [2].
  - The message is a conventional one with no trailer; "Issue: #<n>" is added [2].
  - When git refuses, the tick is taken back [2] (proven by [4]).
- Acceptance criteria:
  - Given a finished task, when it ends, then one commit holds its files and tick [2] (proven by [5])
  - Given a new file the plan does not name, when it ends, then it stops and names the file [2] (proven by [6])
  - Given a task with only its tick to commit, when it ends, then it does not end [2] (proven by [7])
  - Must never: a commit holds a file changed before the task began [3] (proven by [8])
  - Must never: a file that looks like a secret is committed or shown [2] (proven by [9])
- Example: task 3's commit holds the booking code, its test and the tick, and leaves out a note someone was editing.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:104-112
- [2] code: garura:core/components/commands/build-work/scripts/task_step.py:14-35
- [3] code: garura:core/components/commands/build-work/scripts/stage_task.py:18-25
- [4] test: garura:core/components/commands/build-work/scripts/test_task_step.py:311-319
- [5] test: garura:core/components/commands/build-work/scripts/test_task_step.py:110-124
- [6] test: garura:core/components/commands/build-work/scripts/test_task_step.py:172-187
- [7] test: garura:core/components/commands/build-work/scripts/test_task_step.py:214-222
- [8] test: garura:core/components/commands/build-work/scripts/test_stage_task.py:85-93
- [9] test: garura:core/components/commands/build-work/scripts/test_task_step.py:156-171

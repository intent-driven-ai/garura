---
name: build-work
description: Build the open tasks of an issue's task list (tasks/todo.md and tasks/plan.md, written by shape-work) into working, tested code, one task at a time - the test writer writes failing tests first, the builder writes the code without ever seeing them, a script runs the project's tests and build, a floor guard stops any weakening of the quality bar, the builder tidies, and each task ends in its own commit with its tick. /build-work does the next open task and stops; /build-work auto checks the tree is clean, gets one approval and does every open task in dependency order. Stops and asks when a task cannot pass, is ambiguous, or cannot be undone with git revert. Step 5 of doneness. Use when someone types /build-work, says "build the next task" or "build it all", or the task list is approved and code comes next.
user-invocable: true
argument-hint: "[auto] [#issue]"
---
Adapted from addyosmani/agent-skills@57d90c8 .claude/commands/build.md, skills/incremental-implementation/SKILL.md, skills/test-driven-development/SKILL.md, skills/code-simplification/SKILL.md (MIT)

# /build-work

The task list says what to build, in what order. This command builds it in thin, safe pieces:
tests first, then code, then a check by a script, then one commit per task. What it must do and
never do is in `reference/ice.md`. `<C>` is this command's folder (`.claude/skills/build-work/`),
`<I>` the issue's folder (`.garura/project/issues/<issue>/`). Nothing here, and nothing handed to
an agent, ever comes from `<I>/eval/`: that folder is never opened.

## Step 0: Start

1. **Mode.** `auto` or `all` in the arguments: auto mode. Anything else: one task (S1).
2. **Issue.** The `#n` typed, else the number in the branch name (`feature/<n>-...`), else `_unfiled`.
3. **Settings** from `.garura/core/config.yaml`: `human.build-work` (`off` when absent),
   `build-work.tries` (3 when absent), `models.test-writer` and `models.builder`.
4. **Status.** Read `<I>/status/build-work.json`. When it names a task left mid-way, say where the
   last run stopped and why, and start from the next open task (S8). Rewrite the status after
   every step: `{"mode", "task", "step", "round", "start_head", "updated"}`.

## Step 1: Read the plan

1. Stop and say `/shape-work` comes first when `tasks/todo.md` or `tasks/plan.md` is missing.
2. `python3 <C>/scripts/next_task.py next --todo tasks/todo.md --plan tasks/plan.md`
   It reads both files through the shared reader (`_shared/tasks.py`): each task's block in
   `tasks/plan.md`, and its line in `tasks/todo.md` (`- [ ] Task <n>: <title>`, ticked when done).
   When it says the two files disagree, stop and say `/shape-work` must fix the plan first.
   `"all_done": true`: say every task is done and that `/review-work` comes next. A `blocked`
   answer: name the task and what it waits on, and stop.
3. Read `design/DESIGN.md`. Stop and ask when it has no `Test command:` line: the test command is
   the project's own and is never guessed.

## Step 2: Auto mode only, one approval (S2)

1. `python3 <C>/scripts/stage_task.py tree` must report no change outside `tasks/`. When it
   lists one, stop and ask the person to commit or set aside that work, or to say how to handle
   it. A per-task commit must never take in someone else's work.
2. When `tasks/` has uncommitted changes, commit them alone first (`chore(tasks): ...`), through
   the `commit-files` skill, so they do not mix into the first task's commit.
3. `next_task.py list` gives the open tasks in dependency order. With `human.build-work: on`,
   show them, one line each, and wait for an explicit yes ("go", "approved", "yes"). "Looks
   reasonable" or "I guess" is not a yes. With it `off`, record that the stop was skipped.
   This is the only stop between tasks; after it, the work runs to the end or to a stop below.

## Step 3: Build one task

Do these steps for the task `next` named. A checkpoint item instead runs the full check (3c);
when it passes, tick it and commit the tick alone (`chore(tasks): checkpoint <n> passes`).

**3a. Ask before starting (S9).** `next_task.py show --task <id>` gives the task's block in `tasks/plan.md`.
Stop and ask, before any code, when:
- `risk_words` is not empty and the task really touches sign-in, permissions, secrets, a data
  migration, a deletion, payments or a deploy, or anything git revert cannot undo;
- the task covers no criterion id, names no feature page, or its pages contradict each other
  or the design.

Then `python3 <C>/scripts/stage_task.py start --out <I>/status/build-work-task.json` records the
starting commit (`start_head`).

**3b. Red: the tests first (S3).** Start the `test-engineer` agent on `models.test-writer`. Pass
it the task's plan section, the paths of the feature pages it names, `design/DESIGN.md` and
`CONSTRAINTS.md`. Never pass it anything from `<I>/eval/`, the builder's reports, or another
task's unmerged tests. It writes the tests through the `author-failing-tests` skill and returns
each test with the id of the line it checks (`<feature-id>/criterion-<n>` or `<feature-id>/never-<n>`,
numbered as `feature-page.md` says). Then the check:

```
python3 <C>/scripts/run_checks.py --expect red --product product --criteria <fn-x:criterion-1,fn-x:never-1,...> --test-file <each file>
```

When it reports a criterion with no test, or a test that does not fail, send exactly those back
to the agent once. When the check still does not pass, stop and ask. A test that errors is red
only when its message shows the behaviour is missing (a missing module or function), never a
typo of the test's own.

**3c. Green: the code, in rounds (S4, S7).** Start the `code-builder` agent on `models.builder`.
Pass it only: the task's plan section, the feature pages, `design/DESIGN.md`, `CONSTRAINTS.md`
and the check result's `plain` field. Never a test file, a test's code or path, the
test-engineer's answer, or anything from `<I>/eval/`. It writes the code through the
`author-code` skill in build mode. After each round:

```
python3 <C>/scripts/run_checks.py --product product --test-file <each file> --round <n> --tries <build-work.tries>
```

Exit 0: go on. Exit 1: hand the new `plain` result to the builder for the next round, unless
`stop_and_ask` is true; then stop and ask (S7). Exit 2 (no test ran, or the result cannot be read):
stop and ask. A build that breaks is a failure like a test that fails.

**3d. The floor guard (S6).**
`python3 .claude/skills/_shared/floor_guard.py --base <start_head>`. Exit 1: stop and ask, and show
each finding (the move, the file, the line). Exit 2: stop; never read it as clean. Never undo a
finding by hand to get past the guard; the person decides.

**3e. Tidy.** Start `code-builder` again with the same inputs, the last `plain` result and the
`author-code` skill in tidy mode, which follows the simplification practice. Then run 3c's check
and 3d's guard once more. A tidy that turns a test red goes back to the builder once to be
undone; when it is still red, stop and ask.

**3f. Commit the task alone (S5).**
1. `python3 <C>/scripts/next_task.py tick --todo tasks/todo.md --task <id>`
2. `python3 <C>/scripts/stage_task.py files --start <I>/status/build-work-task.json --plan tasks/plan.md --task <id>`
   A file it leaves out as "changed again": stop and ask. Note `outside_plan` in the run record.
3. Through the `commit-files` skill, one group: exactly the `stage` list, a conventional message
   (`feat(<scope>): <task title>`, or `fix`/`refactor` when that is what the task is), a body
   that names each criterion the task now meets, and `Issue: #<n>`. No other trailer.

In one-task mode, stop here (S1). In auto mode, run `next` again and go back to 3a.

## Step 4: Stop and ask

Stop, do not push through, when a step above says so. Leave the task unticked and uncommitted,
set the status to the task and step, and write each question to
`<I>/context/grounding-questions.md` before showing it. Show the person, by
`_shared/asking-a-person.md`: which task, what happened in plain words (the `plain` result, the
guard's findings or the risk), what was tried, and each choice with a proposed answer and what it
rests on. Once they decide, they run `/build-work` (or `/build-work auto`) again, and it resumes
from the next open task (S8).

## Step 5: Record the run

Write `<I>/runs/build-work-<YYYYMMDD-HHMM>.md`: the mode; each task done, with its commit, its
tests and its rounds; each stop and why; what the guard found; the "noticed but not touching"
lists the builder returned; files staged outside the plan; what is left open. Commit it on its own
(`docs(runs): build-work run for #<n>`). Never commit the status file.

Reply in plain words: what now works, which tasks are done and which are left, and what waits
on the person. Commits and paths go after.

## Boundaries

- Never weaken `CONSTRAINTS.md`, skip a test or change a test so the code passes.
- Never stage with `git add -A` or `git add .`; never push.
- Never open `<I>/eval/`, and never pass the builder anything the test writer wrote.

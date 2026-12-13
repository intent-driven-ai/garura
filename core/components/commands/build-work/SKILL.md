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
2. **Issue.** The `#n` typed, else the number in the branch name, else `_unfiled`.
3. **Settings** from `.garura/core/config.yaml`: `human.build-work` (`off` when absent),
   `build-work.tries` (3 when absent), `models.test-writer` and `models.builder`.
4. **Status.** Read `<I>/status/build-work.json`. When it names a task left mid-way, say where the
   last run stopped and start from the next open task (S8). Rewrite it after every step:
   `{"mode", "task", "step", "round", "start_head", "updated"}`.

## Step 1: Read the plan

1. Stop and say `/shape-work` comes first when `tasks/todo.md` or `tasks/plan.md` is missing.
2. `python3 <C>/scripts/next_task.py next --todo tasks/todo.md --plan tasks/plan.md`
   It reads both files through the shared reader (`_shared/tasks.py`): each task's block in
   `tasks/plan.md`, and its line in `tasks/todo.md` (`- [ ] Task <n>: <title>`, ticked when done).
   When it says the two files disagree, stop and say `/shape-work` must fix the plan first.
   `"all_done": true`: say every task is done and `/review-work` comes next. `blocked`: name the
   task and what it waits on, and stop.
3. Read `design/DESIGN.md`. Stop and ask when it has no `Test command:` line; it is never guessed.

## Step 2: Auto mode only, one approval (S2)

1. `python3 <C>/scripts/stage_task.py tree` must report no change outside `tasks/`. When it
   lists one, stop and ask the person to commit or set aside that work.
2. Commit uncommitted changes in `tasks/` alone first (`chore(tasks): ...`, `commit-files`).
3. `next_task.py list` gives the open tasks in dependency order. With `human.build-work: on`,
   show them, one line each, and wait for an explicit yes ("go", "approved", "yes"). "Looks
   reasonable" or "I guess" is not a yes. With it `off`, record that the stop was skipped.
   This is the only stop between tasks; after it, the work runs to the end or to a stop below.

## Step 3: Build one task

Do these steps for the task `next` named. A checkpoint item instead runs the full check (see
"The checkpoint check" below); when it passes, tick it and commit the tick alone
(`chore(tasks): checkpoint <n> passes`).

**Check cadence (S10).** Per task, run only the task's own new tests, the tests of the files it
touched, and the floor guard (a cheap script). Run the full suite, the build and every outside
check in `CONSTRAINTS.md` at each checkpoint and before the run ends, never after every task.

**3a. Ask before starting (S9).** `next_task.py show --task <id>` gives the task's block in `tasks/plan.md`. Stop and
ask, before any code, when `risk_words` is not empty and the task really touches sign-in, permissions, secrets, a data
migration, a deletion, payments, a deploy or anything git revert cannot undo; or when the task covers no criterion id
(a task whose Covers is `setup` is accepted: see 3b), names no feature page, or its pages contradict each other or the
design.

Then `python3 <C>/scripts/stage_task.py start --out <I>/status/build-work-task.json` records `start_head`.

**3b. Red: the tests first (S3).** When `next` says `"setup": true` (the task's Covers is `setup`), skip 3b, 3c and
3e: nothing can fail first. Do the work (through `code-builder`), run each line in `setup_checks` (the task's own
Check line) and go to 3d. It is done when those checks pass and the floor guard is clean; 3f commits it (S12).
Otherwise start the `test-engineer` agent on `models.test-writer`. Pass it the task's plan section, the paths of the
feature pages it names, `design/DESIGN.md` and `CONSTRAINTS.md`. Never pass it anything from `<I>/eval/`, the
builder's reports, or another task's unmerged tests. It writes the tests through the `author-failing-tests` skill and
returns each test with the id of the line it checks (`<feature-id>/criterion-<n>` or `<feature-id>/never-<n>`,
numbered as `feature-page.md` says). The test writer writes one test for each criterion and each "Must never" line and
reports its count against the criteria (S11). Then the check:

```
python3 <C>/scripts/run_checks.py --expect red --product product --criteria <fn-x:criterion-1,fn-x:never-1,...> --test-file <each file>
```

A criterion with no test, or a test that does not fail: send exactly those back to the agent once.
More than three times as many tests as criteria: send it back once to cut the fan-out (S11). Still
failing: stop and ask. A test that errors is red only when its message shows the behaviour is
missing (a missing module or function), never a typo of the test's own.

**3c. Green: the code, in rounds (S4, S7).** Start the `code-builder` agent on `models.builder`. Pass it only: the
task's plan section, the feature pages, `design/DESIGN.md`, `CONSTRAINTS.md` and the check result's `plain` field.
Never a test file, a test's code or path, the test-engineer's answer, or anything from `<I>/eval/`. It writes the code
through the `author-code` skill in build mode. After each round, run only the task's tests (S10); `stage_task.py
related --start <I>/status/build-work-task.json` names them.

```
python3 <C>/scripts/run_checks.py --product product --test-file <each file> --focus <each related test file> --skip-build --round <n> --tries <build-work.tries>
```

Exit 0: go on. Exit 1: hand the new `plain` result to the builder for the next round, unless
`stop_and_ask` is true; then stop and ask (S7). Exit 2 (no test ran, or unreadable): stop and ask.

**3d. The floor guard (S6).**
`python3 .claude/skills/_shared/floor_guard.py --base <start_head>`. Exit 1: stop and ask, and show
each finding (the move, the file, the line). Exit 2: stop; never read it as clean. Never undo a
finding by hand to get past the guard; the person decides.

**3e. Tidy.** Start `code-builder` again with the same inputs, the last `plain` result and the
`author-code` skill in tidy mode, which follows the simplification practice. Then run 3c's check
(focused, as above) and 3d's guard once more. A tidy that turns a test red goes back to the builder once to be
undone; when it is still red, stop and ask.

**3f. Commit the task alone (S5).**
1. `python3 <C>/scripts/next_task.py tick --todo tasks/todo.md --task <id>`
2. `python3 <C>/scripts/stage_task.py files --start <I>/status/build-work-task.json --plan tasks/plan.md --task <id>`
   A file it leaves out as "changed again": stop and ask. Note `outside_plan` in the run record.
3. Through the `commit-files` skill, one group: exactly the `stage` list, a conventional message
   (`feat(<scope>): <task title>`, or `fix`/`refactor` when that is what the task is), a body
   that names each criterion the task now meets, and `Issue: #<n>`. No other trailer.

In one-task mode, stop here (S1). In auto mode, run `next` again and go back to 3a.

## The checkpoint check (S10)

At a checkpoint, and once more before the run ends, run the whole bar:

1. `python3 <C>/scripts/run_checks.py --product product --test-file <every test file> --round 1 --tries <build-work.tries>`
   with no `--focus` and no `--skip-build`: the full suite and the build.
2. Every outside check in the Enforced table of `CONSTRAINTS.md`, on the change since the base
   branch, never the whole history (a secret scanner: `gitleaks git --log-opts="<base>..HEAD" --redact`).
3. A failure goes back to the builder like a failed round (3c) and stops after the tries (S7).

## Step 4: Stop and ask

Stop, do not push through, when a step above says so. Leave the task unticked and uncommitted, set
the status, and write each question to `<I>/context/grounding-questions.md` before showing it.
Show the person, by `_shared/asking-a-person.md`: which task, what happened in plain words, what
was tried, and each choice with a proposed answer and what it rests on. Once they decide, they run
`/build-work` again, and it resumes from the next open task (S8).

## Step 5: Record the run

Run the checkpoint check first when tasks were done since the last checkpoint (S10). Write
`<I>/runs/build-work-<YYYYMMDD-HHMM>.md`: the mode; each task done, with its commit, its tests
(count against criteria) and rounds; each stop and why; what the guard found; the builder's
"noticed but not touching" lists; files staged outside the plan; what is left open. Commit it on
its own (`docs(runs): build-work run for #<n>`). Never commit the status file. Reply in plain
words: what now works, which tasks are done and left, and what waits on the person.

## Boundaries

- Never weaken `CONSTRAINTS.md`, skip a test or change a test so the code passes.
- Never stage with `git add -A` or `git add .`; never push.
- Never open `<I>/eval/`, and never pass the builder anything the test writer wrote.

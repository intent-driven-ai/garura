---
name: build-work
description: Build the open tasks of an issue's task list (tasks/todo.md and tasks/plan.md, written by shape-work) into working, tested code, one task at a time - failing tests first, by a test writer whose tests the builder never sees (at the light depth this session writes both, with no agent), then the code; a script runs the project's tests and build, a floor guard stops any weakening of the quality bar, and each task ends in its own commit with its tick. /build-work does the next open task and stops; /build-work auto checks the tree is clean, gets one approval and does every open task in dependency order. Stops and asks when a task cannot pass, is ambiguous, or cannot be undone with git revert. Step 5 of doneness. Use when someone types /build-work, says "build the next task" or "build it all", or the task list is approved and code comes next.
user-invocable: true
argument-hint: "[auto] [--depth light|standard|deep] [#issue]"
---
# /build-work

This command builds the task list in thin, safe pieces: tests first, then code, then a check by a script, then one
commit per task. What it must do and never do is in `reference/ice.md`. `<C>` is this command's folder
(`.claude/skills/build-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's folder
(`.garura/project/issues/<issue>/`), `<W>` its working folder `<I>/context/build-work/` and `<T>` the task's own,
`<W>/task-<id>/`. Nothing here ever comes from `<I>/eval/`, which is never opened.

## Step 0: Start

1. **Mode.** `auto` or `all` in the arguments: auto mode; else one task (S1). **Issue.** The `#n` typed, else the number
   in the branch name, else `_unfiled`.
2. **Settings** from `.garura/core/config.yaml`: `human.build-work` (`off` when absent), `build-work.tries` (3 when
   absent), `models.test-writer` and `models.builder`.
3. **Status.** Read `<I>/status/build-work.json`. When it names a task left mid-way, say where the last run stopped and
   start from the next open task (S8). Rewrite it after every step: `{"mode": "one" | "auto", "task", "step", "round",
   "start_head", "updated"}`. Then `python3 <S>/run_check.py start --command build-work --issue-dir <I> [--depth <the
   level typed>]` (S13). It writes `<W>/depth.json`, whose `parts` gives each task its own level: a task that touches
   sign-in, permissions, money, personal data, deletion or secrets is never light. Never decide it yourself (S14).

## Step 1: Read the plan

1. When `tasks/todo.md` or `tasks/plan.md` is missing, stop: `/shape-work` comes first.
2. `python3 <C>/scripts/next_task.py next --todo tasks/todo.md --plan tasks/plan.md` gives the next open task. When it
   says the two files disagree, stop and say `/shape-work` must fix the plan first. `"all_done": true`: say every task
   is done and `/review-work` comes next. `blocked`: name the task and what it waits on, and stop.
3. Read `design/DESIGN.md`. Stop and ask when it has no `Test command:` line.
4. **The practice pages (S16).** `start` copied the pages this run must have to `<W>/pages/`; when it is not `ok`,
   tell the person its `plain` line and stop. Run `python3 <S>/gather.py brief --command build-work --issue-dir <I>`,
   start the `context-gatherer` agent with the `prompt` line it prints and no other word, and wait for it: it adds the
   pages this work needs. Give `<W>/pages/` to each skill as `pages`, and read no other context.

## Step 2: Auto mode only, one approval (S2)

1. `python3 <C>/scripts/stage_task.py tree` must report no change outside `tasks/`. When it lists one, stop and ask the
   person to commit or set aside that work. Commit changes in `tasks/` alone first (`chore(tasks)`).
2. `next_task.py list` gives the open tasks in dependency order. With `human.build-work: on`, write the page by
   `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md` (what the tasks deliver together, which
   are risky, the depth), run `python3 <S>/stop_page.py --command build-work --issue-dir <I> --draft <W>/stop-draft.md`,
   show `<W>/stop.md` exactly as it is and wait for an explicit yes ("go", "approved", "yes"; S15). "Looks reasonable"
   or "I guess" is not a yes. Record it: `python3 <S>/run_check.py stop --command build-work --issue-dir <I> --answer
   "<their words, as typed>"`, or `--skipped` with it `off`. This is the only stop between tasks.

## Step 3: Build one task

Do 3a to 3f for the task `next` named. Its level in `parts` says who builds it: at light this session does ("A light
task"), at standard and deep the two agents of 3b and 3c do. A checkpoint item instead runs "The checkpoint check"; when
it passes, tick it and commit the tick alone (`chore(tasks): checkpoint <n> passes`).

**Each agent starts from a brief (S13).** `python3 <S>/agent_brief.py --agent <name> --job <tests, code, tidy, setup or
checkpoint> --task <id> --run <W> --input "<what it is>"=<path> ...` writes it and refuses what the agent must never
receive. Start the agent with the `prompt` line it prints and no other word. Refused: change the input, not the limits.

**Check cadence (S10).** Per task, run only the task's own new tests, the tests of the files it touched, and the floor
guard. The full suite, the build and the outside checks run at each checkpoint and before the run ends. Only at the deep
depth do they also run for each task, after 3e: `python3 <C>/scripts/outside_checks.py --depth-file <W>/depth.json
--base <base branch> --task <id> --out <T>/outside.json --log <T>/outside.txt` (S14).

**A light task (S14).** Start no agent and write no brief. Before the first one, read once for the whole run:
`design/DESIGN.md`, `CONSTRAINTS.md`, the `capability.md` of each capability the open tasks name, and the skills
`author-failing-tests`, `author-code` and `commit-files` with the copied pages they name. Read the skills as files
(`.claude/skills/<name>/SKILL.md`): starting one moves the session to its model. Open none of these again. Then:
1. 3a, then read the task's own feature pages and the code it touches, no other page.
2. Write its failing tests (`author-failing-tests`, task mode) and run 3b's check. No code before it says `"ok": true`.
3. Write the code (`author-code`, build mode), tidy it, and run 3c's check with `--since-red <T>/red.json`, which fails
   when a test changed since it was seen to fail. A test that is wrong: take the code out, correct the test, run 3b's
   check again, put the code back. Each failed check is a round, and `stop_and_ask` stops you (S7).
4. 3d and 3f. Run scripts that follow each other in one call.

**3a. Ask before starting (S9).** `next_task.py show --task <id>` gives the task's block in `tasks/plan.md`. Stop and
ask, before any code, when `risk_words` is not empty and the task really touches sign-in, permissions, secrets, a data
migration, a deletion, payments, a deploy or anything git revert cannot undo; or when the task covers no criterion id (a
task whose Covers is `setup` is accepted), names no feature page, or its pages contradict each other or the design. Then
`python3 <C>/scripts/stage_task.py start --out <I>/status/build-work-task.json` records `start_head`.
**A set-up task** (`"setup": true`) skips 3b, 3c and 3e: nothing can fail first. Do the work (at light yourself, else
`code-builder`, job `setup`), run each line in `setup_checks`, and go to 3d (S12).

**3b. Red: the tests first (S3).** Start the `test-engineer` agent on `models.test-writer`, job `tests`. Its brief holds
the feature pages the task names and the `capability.md` beside each (the refusal messages), `design/DESIGN.md` and
`CONSTRAINTS.md`, and never anything from `<I>/eval/`, the builder's reports, or another task's unmerged tests. It
writes the tests through the `author-failing-tests` skill, one for each criterion and each "Must never" line, each with
the id of the line it checks (`<feature-id>/criterion-<n>` or `<feature-id>/never-<n>`), and reports its count (S11):
`python3 <C>/scripts/run_checks.py --expect red --product product --criteria <fn-x:criterion-1,fn-x:never-1,...> --test-file <each file> --out <T>/red.json`
A criterion with no test, or a test that does not fail: send exactly those back once, in a new brief. More than three
times as many tests as criteria: cut the fan-out, once (S11). Still failing: stop and ask. A test that errors is red
only when its message shows the behaviour is missing (a module or function), never a typo of its own.

**3c. Green: the code, in rounds (S4, S7).** Start the `code-builder` agent on `models.builder`, job `code`. Its brief
holds only the feature and capability pages, `design/DESIGN.md`, `CONSTRAINTS.md` and the check result in plain words
(`--plain <T>/red.json`, later `<T>/green.json`), never a test, its path or the test-engineer's answer. It writes the
code through the `author-code` skill in build mode. After each round, run only the task's tests (S10); `stage_task.py
related --start <I>/status/build-work-task.json` names them.
`python3 <C>/scripts/run_checks.py --product product --test-file <each file> --focus <each related test file> --skip-build --round <n> --tries <build-work.tries> --out <T>/green.json`
Exit 0: go on. Exit 1: write the builder a new brief for the next round, unless `stop_and_ask` is true; then stop and
ask (S7). Exit 2 (no test ran, or unreadable): stop and ask.

**3d. The floor guard (S6).** `python3 <S>/floor_guard.py --base <start_head> --out <T>/floor.json`. Exit 1: stop and
ask, and show each finding (the move, the file, the line); never undo one by hand. Exit 2: stop, it is not clean.

**3e. Tidy.** Start `code-builder` again, job `tidy`: the same inputs, the last result, and `--say` to use `author-code`
in tidy mode. Then run 3c's check and 3d's guard once more. A tidy that turns a test red goes back to the builder once
to be undone; when it is still red, stop and ask.

**3f. Commit the task alone (S5).**
1. `python3 <C>/scripts/next_task.py tick --todo tasks/todo.md --task <id>`
2. `python3 <C>/scripts/stage_task.py files --start <I>/status/build-work-task.json --plan tasks/plan.md --task <id>` A
   file it leaves out as "changed again": stop and ask. Note `outside_plan` in the run record.
3. Through the `commit-files` skill (`pages`), one group: exactly the `stage` list, a conventional message
   (`feat(<scope>): <task title>`, or `fix`/`refactor`), a body naming each criterion the task now meets, and `Issue:
   #<n>`. No other trailer.
4. In one-task mode, stop here (S1). In auto mode, run `next` again and go back to 3a.

## The checkpoint check: at a checkpoint, and once more before the run ends (S10)

1. `python3 <C>/scripts/outside_checks.py --depth-file <W>/depth.json --base <base branch> --out <W>/outside-checks.json
   --log <W>/outside-checks.txt`: the Enforced table of `CONSTRAINTS.md`, on the change since the base branch: types and
   secrets only when every task since the last checkpoint is light, else all (S14).
2. `python3 <C>/scripts/run_checks.py --product product --test-file <every test file> --round 1 --tries
   <build-work.tries>` with no `--focus`, and `--out <W>/bar.json`: the full suite and the build (add `--skip-build`
   only when the first answer says `"covers": "types and secrets"`).
3. A failure is a failed round of 3c (job `checkpoint`; at light yours to fix) and stops after the tries (S7).

## Step 4: Stop and ask

When a step above says so, leave the task unticked and uncommitted, set the status, and write each question to
`<I>/context/grounding-questions.md` before showing it. Show, by `_shared/asking-a-person.md`: which task, what
happened, what was tried, and each choice with a proposed answer and its basis. Then they run `/build-work` again (S8).

## Step 5: Record the run

Run the checkpoint check first when tasks were done since the last checkpoint (S10). Write
`<I>/runs/build-work-<YYYYMMDD-HHMM>.md`: the mode; each task done, with its commit, its tests (count against criteria)
and rounds; each stop and why; what the guard found; the builder's "seen, left alone" lists; files staged outside the
plan; what is left open. Keep each agent's `rests_on` in `<W>/rests-on/<agent>-<task>.json`. Unless the run stopped to
ask, close it (S13): `python3 <S>/run_check.py check --command build-work --issue-dir <I> --record <that file>`. It sets
the status to `done` only when every task left its checks, guard and commit, in order, and no agent read what it may not
see. Not `ok`: do the step it names and run it again; what cannot be put right leaves the run **incomplete**, and the
reply says what is missing. Never write `done` by hand. Commit the record alone (`docs(runs): build-work run for #<n>`),
never the status file. Reply: what now works, which tasks are done and left, what waits on them.

## Boundaries

- Never weaken `CONSTRAINTS.md`, skip a test or change a test so the code passes.
- Never stage with `git add -A` or `git add .`; never push. Never open `<I>/eval/`.

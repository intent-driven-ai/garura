---
name: build-work
description: Build the open tasks of an issue's task list (tasks/todo.md and tasks/plan.md, written by shape-work) into working, tested code, one task at a time - the test writer writes failing tests first, the builder writes the code without ever seeing them, a script runs the project's tests and build, a floor guard stops any weakening of the quality bar, the builder tidies, and each task ends in its own commit with its tick. /build-work does the next open task and stops; /build-work auto checks the tree is clean, gets one approval and does every open task in dependency order. Stops and asks when a task cannot pass, is ambiguous, or cannot be undone with git revert. Step 5 of doneness. Use when someone types /build-work, says "build the next task" or "build it all", or the task list is approved and code comes next.
user-invocable: true
argument-hint: "[auto] [--depth light|standard|deep] [#issue]"
---
Adapted from addyosmani/agent-skills@57d90c8 .claude/commands/build.md, skills/incremental-implementation/SKILL.md, skills/test-driven-development/SKILL.md, skills/code-simplification/SKILL.md (MIT)

# /build-work

The task list says what to build, in what order. This command builds it in thin, safe pieces: tests first, then code,
then a check by a script, then one commit per task. What it must do and never do is in `reference/ice.md`. `<C>` is this
command's folder (`.claude/skills/build-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's folder
(`.garura/project/issues/<issue>/`), `<W>` its working folder `<I>/context/build-work/` and `<T>` the task's own,
`<W>/task-<id>/`. Nothing here, and nothing handed to an agent, ever comes from `<I>/eval/`, which is never opened.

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

1. Stop and say `/shape-work` comes first when `tasks/todo.md` or `tasks/plan.md` is missing.
2. `python3 <C>/scripts/next_task.py next --todo tasks/todo.md --plan tasks/plan.md` reads both files through the shared
   reader (`_shared/tasks.py`): each task's block in `tasks/plan.md`, and its line in `tasks/todo.md` (`- [ ] Task <n>:
   <title>`, ticked when done). When it says the two files disagree, stop and say `/shape-work` must fix the plan first.
   `"all_done": true`: say every task is done and `/review-work` comes next. `blocked`: name the task and what it waits
   on, and stop.
3. Read `design/DESIGN.md`. Stop and ask when it has no `Test command:` line; it is never guessed.

## Step 2: Auto mode only, one approval (S2)

1. `python3 <C>/scripts/stage_task.py tree` must report no change outside `tasks/`. When it lists one, stop and ask the
   person to commit or set aside that work. Commit changes in `tasks/` alone first (`chore(tasks): ...`, `commit-files`).
2. `next_task.py list` gives the open tasks in dependency order. With `human.build-work: on`, write the page by
   `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md` (what the tasks deliver together, which
   are risky, the depth), run `python3 <S>/stop_page.py --command build-work --issue-dir <I> --draft <W>/stop-draft.md`,
   show `<W>/stop.md` exactly as it is and wait for an explicit yes ("go", "approved", "yes"; S15). "Looks reasonable"
   or "I guess" is not a yes. Record it: `python3 <S>/run_check.py stop --command build-work --issue-dir <I> --answer
   "<their words, as typed>"`, or `--skipped` with it `off`. This is the only stop between tasks.

## Step 3: Build one task

**Each agent starts from a brief (S13).** `python3 <S>/agent_brief.py --agent <name> --run <W> --task <id> --input
"<what it is>"=<path> ...` writes it, refuses what the agent must never receive, and takes the test paths out of the
builder's copy of the task. Start the agent with the `prompt` line it prints and no other word. Refused: change what you
hand over, never the limits.

Do these steps for the task `next` named. A checkpoint item instead runs the full check (see "The checkpoint check"
below); when it passes, tick it and commit the tick alone (`chore(tasks): checkpoint <n> passes`).

**Check cadence (S10).** Per task, run only the task's own new tests, the tests of the files it touched, and the floor
guard. The full suite, the build and the outside checks run at each checkpoint and before the run ends. Only at the deep
depth do they also run for each task, after 3e: `python3 <C>/scripts/outside_checks.py --depth-file <W>/depth.json
--base <base branch> --task <id> --out <T>/outside.json --log <T>/outside.txt` (S14).

**3a. Ask before starting (S9).** `next_task.py show --task <id>` gives the task's block in `tasks/plan.md`. Stop and
ask, before any code, when `risk_words` is not empty and the task really touches sign-in, permissions, secrets, a data
migration, a deletion, payments, a deploy or anything git revert cannot undo; or when the task covers no criterion id (a
task whose Covers is `setup` is accepted: see 3b), names no feature page, or its pages contradict each other or the
design. Then `python3 <C>/scripts/stage_task.py start --out <I>/status/build-work-task.json` records `start_head`.

**3b. Red: the tests first (S3).** When `next` says `"setup": true` (the task's Covers is `setup`), skip 3b, 3c and 3e:
nothing can fail first. Do the work (through `code-builder`, with a brief), run each line in `setup_checks` (the task's
own Check line) and go to 3d. It is done when those checks pass and the floor guard is clean; 3f commits it (S12). When
`parts` says the task is `light`, 3b and 3c are one session of one agent (S14): write the `code-builder` brief with 3b's
inputs, `--text <C>/reference/light-request.md` and `--say` with the red check below; it writes the tests, sees them
fail, then writes the code and tidies. Confirm with 3c's check and `--since-red <T>/red.json`, then 3d.

Otherwise start the `test-engineer` agent on `models.test-writer`. Its brief holds the task, the feature pages it names
and the `capability.md` beside each (the refusal messages), `design/DESIGN.md` and `CONSTRAINTS.md`, and never anything
from `<I>/eval/`, the builder's reports, or another task's unmerged tests. It writes the tests through the
`author-failing-tests` skill, one for each criterion and each "Must never" line, each with the id of the line it checks
(`<feature-id>/criterion-<n>` or `<feature-id>/never-<n>`), and reports its count against the criteria (S11). Then:
`python3 <C>/scripts/run_checks.py --expect red --product product --criteria <fn-x:criterion-1,fn-x:never-1,...> --test-file <each file> --out <T>/red.json`
A criterion with no test, or a test that does not fail: send exactly those back once, in a new brief. More than three
times as many tests as criteria: send it back once to cut the fan-out (S11). Still failing: stop and ask. A test that
errors is red only when its message shows the behaviour is missing (a module or function), never a typo of its own.

**3c. Green: the code, in rounds (S4, S7).** Start the `code-builder` agent on `models.builder`. Its brief holds only
the task, the feature and capability pages, `design/DESIGN.md`, `CONSTRAINTS.md` and the check result in plain words
(`--plain <T>/red.json`, later `<T>/green.json`): never a test file, a test's code or path, the test-engineer's answer,
or anything from `<I>/eval/`. It writes the code through the `author-code` skill in build mode. After each round, run
only the task's tests (S10); `stage_task.py related --start <I>/status/build-work-task.json` names them.
`python3 <C>/scripts/run_checks.py --product product --test-file <each file> --focus <each related test file> --skip-build --round <n> --tries <build-work.tries> --out <T>/green.json`
Exit 0: go on. Exit 1: write the builder a new brief for the next round, unless `stop_and_ask` is true; then stop and
ask (S7). Exit 2 (no test ran, or unreadable): stop and ask.

**3d. The floor guard (S6).** `python3 .claude/skills/_shared/floor_guard.py --base <start_head> --out <T>/floor.json`.
Exit 1: stop and ask, and show each finding (the move, the file, the line). Exit 2: stop; never read it as clean. Never
undo a finding by hand to get past the guard; the person decides.

**3e. Tidy.** Start `code-builder` again with a new brief: the same inputs, the last result, and `--say` to use the
`author-code` skill in tidy mode. Then run 3c's check (focused, as above) and 3d's guard once more. A tidy that turns a
test red goes back to the builder once to be undone; when it is still red, stop and ask.

**3f. Commit the task alone (S5).**
1. `python3 <C>/scripts/next_task.py tick --todo tasks/todo.md --task <id>`
2. `python3 <C>/scripts/stage_task.py files --start <I>/status/build-work-task.json --plan tasks/plan.md --task <id>` A
   file it leaves out as "changed again": stop and ask. Note `outside_plan` in the run record.
3. Through the `commit-files` skill, one group: exactly the `stage` list, a conventional message (`feat(<scope>): <task
   title>`, or `fix`/`refactor`), a body naming each criterion the task now meets, and `Issue: #<n>`. No other trailer.

In one-task mode, stop here (S1). In auto mode, run `next` again and go back to 3a.

## The checkpoint check (S10)

At a checkpoint, and once more before the run ends:

1. `python3 <C>/scripts/outside_checks.py --depth-file <W>/depth.json --base <base branch> --out <W>/outside-checks.json
   --log <W>/outside-checks.txt`: the Enforced table of `CONSTRAINTS.md`, on the change since the base branch, never the
   whole history. It runs types and secrets only when every task since the last checkpoint is light, else all (S14).
2. `python3 <C>/scripts/run_checks.py --product product --test-file <every test file> --round 1 --tries
   <build-work.tries>` with no `--focus`, and `--out <W>/bar.json`: the full suite and the build (add `--skip-build` only
   when the first answer says `"covers": "types and secrets"`).
3. A failure goes back to the builder like a failed round (3c) and stops after the tries (S7).

## Step 4: Stop and ask

Stop, do not push through, when a step above says so. Leave the task unticked and uncommitted, set the status, and write
each question to `<I>/context/grounding-questions.md` before showing it. Show, by `_shared/asking-a-person.md`: which task,
what happened in plain words, what was tried, and each choice with a proposed answer and what it rests on. Once they
decide, they run `/build-work` again, from the next open task (S8).

## Step 5: Record the run

Run the checkpoint check first when tasks were done since the last checkpoint (S10). Write
`<I>/runs/build-work-<YYYYMMDD-HHMM>.md`: the mode; each task done, with its commit, its tests (count against criteria)
and rounds; each stop and why; what the guard found; the builder's "noticed but not touching" lists; files staged
outside the plan; what is left open. Unless the run stopped to ask, close it (S13): `python3 <S>/run_check.py check
--command build-work --issue-dir <I> --record <that file>`. It adds the depth to the record, and sets the status to
`done` only when every task left its brief, red and green checks, guard and commit, in order, and no agent opened what
it may not see. Not `ok`: do the step it names and run it again; what cannot be put right leaves the run **incomplete**,
and the reply says what is missing. Never write `done` by hand. Commit the record on its own (`docs(runs): build-work
run for #<n>`), never the status file. Reply in plain words: what now works, which tasks are done and left, and what
waits on the person.

## Boundaries

- Never weaken `CONSTRAINTS.md`, skip a test or change a test so the code passes.
- Never stage with `git add -A` or `git add .`; never push.
- Never open `<I>/eval/`, and never pass the builder anything the test writer wrote.

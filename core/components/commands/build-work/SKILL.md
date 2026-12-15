---
name: build-work
description: Build the open tasks of an issue's task list and plan (written by shape-work) into working, tested code, one task at a time - failing tests first, by a test writer whose tests the builder never sees (with checks.test-writer on same, this session writes both, with no agent), then the code; a script runs the project's tests and build, a floor guard stops any weakening of the quality bar, and each task ends in its own commit with its tick. /build-work does the next open task and stops; /build-work auto checks the tree is clean, gets one approval and does every open task in dependency order. Stops and asks when a task cannot pass, is ambiguous, or cannot be undone with git revert. Step 5 of doneness. Use when someone types /build-work, says "build the next task" or "build it all", or the task list is approved and code comes next.
user-invocable: true
argument-hint: "[auto] [--depth light|standard|deep] [#issue]"
---
# /build-work

This command builds the task list in thin, safe pieces: tests first, then code, then a check by a script, then one
commit per task. The rest is in `reference/ice.md`. `<C>` is this command's folder (`.claude/skills/build-work/`),
`<S>` is `.claude/skills/_shared/`, `<I>` the issue's folder (`.garura/project/issues/<issue>/`), `<W>` its working folder
`<I>/context/build-work/`, `<T>` the task's own, `<W>/task-<id>/`, and `<specs>`, `<arch>`, `<ux>`, `<product>`, `<evidence>`,
`<checkpoint>` the paths `start` prints in `places`. Nothing here ever comes from `<evidence>/eval/`, which is never opened.

## Step 0: Start

1. **Mode.** `auto` or `all` in the arguments: auto mode; else one task (S1).
2. **Start**, in one call (S13): `python3 <S>/run_check.py start --command build-work --mode <auto or one> [--issue <n
   typed>] [--depth <the level typed>]`. It finds the issue (the number typed, else the branch's) and prints its folder
   as `issue_dir`, copies the practice pages to `<W>/pages/`, and prints `stop`, `tries`, `models` and the settings,
   with the tasks that differ from the rest because they are risky, and in `depth` what they come to. Work by these and
   never decide one yourself (S14). Not `ok`: tell the person its `plain` line and stop. Say the `depth` line.
3. **The gatherer (S16).** Start the `context-gatherer` agent with the `gather` line it prints and no other word, at `gather_effort`, and
   wait for it: it adds the pages this work needs. Give `<W>/pages/` to each skill as `pages`, and read no other
   context.
4. A run left mid-way goes on from the next open task, which `<specs>/todo.md` names (S8).

## Step 1: Read the plan

1. When `<specs>/todo.md` or `<specs>/plan.md` is missing, stop: `/shape-work` comes first.
2. Read `<arch>/DESIGN.md`. Stop and ask when it has no `Test command:` line.
3. `first`, which start printed, is the next open item with its plan block (`section`), its `risk_words` and where it
   starts (`start_head`); in auto mode with every open item in `order`. Not `ok`: tell the person its `plain` line (the
   files disagree, or an auto run found work nobody committed) and stop. `"all_done": true`: say every task is done and
   `/merge-work` comes next. `blocked`: name what it waits on, and stop.

## Step 2: Auto mode only, one approval (S2)

With `stop` on, write the page by `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md`: what the
tasks of `order` deliver together, which are risky, the `depth` line. Show it exactly as it is and wait for an explicit
yes ("go", "approved", "yes"; S15). "Looks reasonable" or "I guess" is not a yes. Before they see it, run `python3
<S>/stop_page.py --command build-work --issue-dir <I> --draft <W>/stop-draft.md` and show `<W>/stop.md`. Record the yes:
`python3 <S>/run_check.py stop --command build-work --issue-dir <I> --answer "<their words, as typed>"`. Only a
risky task (3a) stops after this.

## Step 3: Build one task

Do 3a to 3e for the task `first.next` names. Its `checks.test-writer` says who builds it: at `same` this session does
("In one session"), at `separate` the two agents of 3b and 3c do. A checkpoint item instead runs "The checkpoint check";
when it passes, end it as in 3e (`chore(tasks): checkpoint <n> passes`); both answers below must be there, ok and new.

**Each agent starts from a brief (S13).** `python3 <S>/agent_brief.py --agent <name> --job <tests, code, tidy, setup or
checkpoint> --task <id> --run <W> --input "<what it is>"=<path> ...` writes it and refuses what the agent must never
receive. Start the agent with the `prompt` line it prints and no other word, at the `effort` it prints. Refused: change the input, not the limits.

**Check cadence (S10).** Per task, run only the task's own new tests, the tests of the files it touched, and the floor
guard. The full suite, the build and the outside checks run at each checkpoint and before the run ends. Only with
`checks.quality-bar` on `every-task` do they also run for each task, after 3d: `python3 <C>/scripts/outside_checks.py
--depth-file <W>/depth.json --base <base branch> --task <id> --out <T>/outside.json --log <T>/outside.txt` (S14).

**In one session (S14).** Start no agent and write no brief. Before the first one, read once for the whole run:
`<arch>/DESIGN.md`, `<arch>/CONSTRAINTS.md`, `<ux>/SCREENS.md` and `DESIGN-SYSTEM.md`, the `capability.md` of each open task's
capability, and the skills `author-failing-tests`, `author-code` and `commit-files` with the copied pages they name. Read the skills as files
(`.claude/skills/<name>/SKILL.md`): starting one moves the session to its model. Open none of these again. Then:
1. 3a, then read the task's own feature pages, the flow its screen is in and the code it touches, no other page.
2. Write its failing tests (`author-failing-tests`, task mode) and run 3b's check. No code before it says `"ok": true`.
3. Write the code (`author-code`, build mode), tidy it, and run 3c's check with `--since-red <T>/red.json`, which fails
   when a test changed since it was seen to fail. A test that is wrong: take the code out, correct the test, run 3b's
   check again, put the code back. Each failed check is a round, and `stop_and_ask` stops you (S7).
4. 3e. Run scripts that follow each other in one call.

**3a. Ask before starting (S9, S17).** Read the task's `section`. It is risky when it really touches sign-in,
permissions, secrets, a data migration, a deletion, payments, a deploy or anything git revert cannot undo: `risk_words`
and `revert_flags` say where to look, and you judge. Before any code of a risky task:
- `checks.doubt-check` on `once` or `twice`: do what `<S>/doubt-check.md` says, then go on after their yes, in auto too.
- `off`: stop and ask (Step 4), and say on that page that nobody doubted this approach.

A task whose `risk_words` mean nothing risky gets `--not-risky "<why>"` in 3e, and no stop. Stop and ask too when it
covers no criterion id (Covers `setup` is accepted), names no feature page, or its pages contradict each other or the
design. **A set-up task** (`"setup": true`) skips 3b, 3c and 3d: nothing can fail first. Do the work (at `same`
yourself, else `code-builder`, job `setup`), run each line in `setup_checks`, and go to 3e (S12).

**3b. Red: the tests first (S3).** Start the `test-engineer` agent on `models.test-writer`, job `tests`. Its brief holds
the feature pages the task names and the `capability.md` beside each (the refusal messages), `<arch>/DESIGN.md`,
`<arch>/CONSTRAINTS.md` and the source of the screen the task names (`<ux>/screens/<flow>.md` or `SCREENS.md`), and never anything from `<evidence>/eval/`, the builder's reports, or another task's unmerged tests. It
writes the tests through the `author-failing-tests` skill, one for each criterion and each "Must never" line, each with
the id of the line it checks (`<feature-id>/criterion-<n>` or `<feature-id>/never-<n>`), and reports its count (S11):
`python3 <C>/scripts/run_checks.py --expect red --product <product> --criteria <fn-x:criterion-1,fn-x:never-1,...> --test-file <each file> --out <T>/red.json`
A criterion with no test, or a test that does not fail: send exactly those back once, in a new brief. More than three
times as many tests as criteria: cut the fan-out, once (S11). Still failing: stop and ask. A test that errors is red
only when its message shows the behaviour is missing (a module or function), never a typo of its own.

**3c. Green: the code, in rounds (S4, S7).** Start the `code-builder` agent on `models.builder`, job `code`. Its brief
holds only those pages, for a screen also `<ux>/DESIGN-SYSTEM.md`, and the check result in plain words
(`--plain <T>/red.json`, later `<T>/green.json`), never a test, its path or the test-engineer's answer. It writes the
code through the `author-code` skill in build mode. After each round, run only the task's tests and those of the files it
touched (S10):
`python3 <C>/scripts/run_checks.py --product <product> --test-file <each file> --since-start <checkpoint>/build-work-task.json --skip-build --round <n> --tries <tries> --out <T>/green.json`
Exit 0: go on. Exit 1: write the builder a new brief for the next round, unless `stop_and_ask` is true; then stop and
ask (S7). Exit 2 (no test ran, or unreadable): stop and ask.

**3d. Tidy.** Start `code-builder` again, job `tidy`: the same inputs, the last result, and `--say` to use `author-code`
in tidy mode. Then run 3c's check once more. A tidy that turns a test red goes back to the builder once to be undone;
when it is still red, stop and ask.

**3e. End the task: the guard, its own commit, the next one (S5, S6).** One call:
`python3 <C>/scripts/task_step.py finish --issue-dir <I> --task <id> [--auto] --message "<message>"`
The message follows the `commit-files` skill's rules: `feat(<scope>): <task title>` (or `fix`, `refactor`), and a body
naming each criterion the task now meets; no trailer. The script wants the red and green results, runs the floor guard,
ticks the task, commits its own files alone and begins the next item. Exit 1 with `unplanned`: new files the plan does not
name. Run it again at once, also in auto mode: `--made` names the ones you or this task's agents wrote, by their answers,
and `--leave` the others, which stay out. Never guess. Any other exit 1: nothing was ticked or committed; show its `plain`
line, stop and ask, and never undo a finding by hand. `guard: off`: say in the reply that it stays owed. Keep
`outside_plan` and `left_out` for the reply. In one-task mode, stop here (S1). In auto mode, go back to 3a.

## The checkpoint check: at a checkpoint, and once more before the run ends (S10)

1. `python3 <C>/scripts/outside_checks.py --depth-file <W>/depth.json --base <base branch> --out <W>/outside-checks.json
   --log <W>/outside-checks.txt`: the Enforced table of `<arch>/CONSTRAINTS.md`, on the change since the base branch (S14).
2. `python3 <C>/scripts/run_checks.py --product <product> --test-file <every test file> --round 1 --tries <tries>` with no
   `--focus`, and `--out <W>/bar.json`: the full suite and the build (add `--skip-build` only when the first answer says
   `"covers": "types and secrets"`).
3. A failure is a failed round of 3c (job `checkpoint`; at `same` yours to fix) and stops after the tries (S7).

## Step 4: Stop and ask

When a step above says so, leave the task unticked and uncommitted, and write each question to
`<I>/context/grounding-questions.md` before showing it. Show, by `_shared/asking-a-person.md`: which task, what
happened, what was tried, and each choice with a proposed answer and its basis. Then they run `/build-work` again (S8).

## Step 5: Close the run (S13)

Run the checkpoint check first when tasks were done since the last checkpoint (S10). A run that stopped to ask is not
closed. Else, as `evidence` says:
- `off`: write nothing. Commit `<evidence>` when it holds a new approval.
- `summary`: `python3 <S>/run_check.py check --command build-work --issue-dir <I> --summary "<at most 100 words: the
  tasks, what was decided, what was seen and left alone, what is left open>"` writes the run record and checks the run.
  Not `ok`: do the step it names and run it again, else the run is **incomplete** and the reply says so.
- `full`: the status after each step (`mode`, `task`, `step`, `round`, `start_head`) and the run record, by
  `_shared/keeping-records.md`: the mode; each task done, with its commit, its tests (count against criteria) and
  rounds; each stop and why; each doubt, its findings and what was done with them; what the guard found; the builder's
  "seen, left alone" lists; files staged outside the plan; what is left open.

Commit `<evidence>` alone (`docs(runs): build-work run for #<n>`), never the status file. Reply: what now works, which
tasks are done and left, what waits on them. With none left, `/merge-work` comes next: it reviews and lands the change.

## Boundaries

- Never weaken `<arch>/CONSTRAINTS.md`, skip a test or change a test so the code passes.
- Never stage with `git add -A` or `git add .`; never push. Never open `<evidence>/eval/`.

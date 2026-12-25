---
name: build-work
description: Build the open tasks of an issue's task list and plan (written by shape-work) into working, tested code, one task at a time - failing tests first, by a test writer whose tests the builder never sees (with checks.test-writer on same, one builder writes both, the tests first), then the code; a script runs the project's tests and build, a floor guard stops any weakening of the quality bar, and each task ends in its own commit with its tick. /build-work does the next open task and stops; /build-work auto checks the tree is clean, gets one approval and does every open task in dependency order. Stops and asks when a task cannot pass, is ambiguous, or cannot be undone with git revert. Step 5 of doneness. Use when someone types /build-work, says "build the next task" or "build it all", or the task list is approved and code comes next.
user-invocable: true
model: sonnet
argument-hint: "[<product>] [--code <repository>] [auto] [--depth light|standard|deep] [--rc] [#issue]"
---
# /build-work

This command holds the workflow: who does each step, where it stops for the person, and which script checks the result.
The test writer writes the failing tests, the builder the code, and fresh eyes doubt a risky approach. Read, write and
judge none of the product, the design or the code yourself: what you need stands in what the scripts print and the agents
hand in. Only you speak to the person. What it must do and never do is in `reference/ice.md`.

`<C>` is this command's folder (`.claude/skills/build-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's folder,
`<W>` its working folder `<I>/context/build-work/`, `<T>` the task's own, `<W>/task-<id>/`, and `<specs>`, `<arch>`, `<ux>`,
`<product>`, `<evidence>`, `<checkpoint>` the paths `start` prints in `places`. Nothing ever comes from `<evidence>/eval/`.

## Step 0: Start

1. **Mode.** `auto` or `all` in the arguments: auto mode; else one task (S1).
2. **Start**, in one call (S13): `python3 <S>/run_check.py start --command build-work --mode <auto or one> [--issue <n
   typed>] [--product <the product typed first>] [--depth <the level typed>] [--code <the repository typed>] [--rc, when typed]`. It prints the issue's folder as `issue_dir`
   (the number typed, else the branch's), `product` (the one typed, else the issue's, else the only one), `stop`, `tries`,
   `models`, the settings with the risky tasks, and in `depth` what they come to: say that line, and never decide a setting
   yourself (S14). Not `ok` (also a typed #n another issue's branch holds, S19): tell its `plain` line and stop. No gatherer starts (S16). When it prints `repository`, read `<S>/code-apart.md` first (S20).
3. `first`, which start printed, is the next open item with its plan block (`section`), `risk_words`, `revert_flags` and
   `start_head`; in auto mode with every open item in `order`. A run left mid-way goes on from the next open task (S8). Not `ok`: tell
   the person its `plain` line (no task list yet: `/shape-work` comes first) and stop. `"all_done": true`: say so, and that
   `/merge-work` comes next. `blocked`: name what it waits on, and stop. `code_committed`: go to 3e at once, and start no agent.

## Step 1: Auto mode only, one approval (S2)

With `stop` on, write the page by `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md`, from what
`first` printed: the tasks of `order` by their titles, which are risky, the `depth` line. Run `python3 <S>/stop_page.py
--command build-work --issue-dir <I> --draft <W>/stop-draft.md`, show `<W>/stop.md` exactly as it is, and wait for an
explicit yes ("go", "approved", "yes"; S15); "looks reasonable" is none. Record it: `python3 <S>/run_check.py stop
--command build-work --issue-dir <I> --answer "<their words, as typed>"`. Only a risky task (3a) stops after this.

## Step 2: How every agent is started, and what comes back (S13, S16, S18)

- **The brief.** `python3 <S>/agent_brief.py --agent <name> --job <job> --task <id> --run <W> --input "<what it
  is>"=<path> ... [--say "<words>"] [--plain <a check's answer>]` writes it, refuses what the agent must never receive, and
  tells the agent how to ask for what its role must know and how to hand its work in. Refused: change the input, not the
  limits. Start the agent with the `prompt` line it prints and no other word, at the `effort` it prints: the
  `test-engineer` on `models.test-writer`, the `code-builder` on `models.builder`, the `fresh-eyes-reviewer` on
  `models.reviewer`. Never start a fork.
- **What comes back.** When the agent ended: `python3 <S>/handoff.py next --command build-work --issue-dir <I> --role
  <name>`. `go-on`: go on, with `says`, `notes`, `ask` and `changed` (the files it wrote) kept for the commit and the reply.
  `ask`: the agent needs a person's answer and wrote its handoff; ask its questions as Step 4 does, then start it again
  with their decision in `--say`. `stop`: tell the person `plain`, and stop.
- **Woken or new (S18).** A task is one job of its builder: after the approach and each round of code it writes its
  handoff and hands in `mid-job`; the tidy (at `same`, the task's commit) ends the job with `done`, and an agent that handed
  in `done` is never woken. When it goes on with its task and `wake` was true, send the new brief's `prompt` line to that
  agent (SendMessage, with its id); else start a new one, `--input "where the last one stopped"=<W>/<name>/handoff.md`.
  A new task always starts new agents. Only files and JSON pass on: never the chat with the person.

## Step 3: Build one task

Do 3a to 3e for the task `first.next` names; its `checks.test-writer` says who builds it. A checkpoint item instead runs
"The checkpoint check", ended as in 3e when it passes (`chore(tasks): checkpoint <n> passes`).

**Check cadence (S10).** Per task, only its new tests, those of the files it touched and the floor guard run; 3c's green
check is the proof, never the builder's run. Where `<arch>/DESIGN.md` says `Test files run apart: yes`, run_checks.py runs the test files apart, one more only while the machine has room, and a file failing only beside others again alone; its `plain` says how.
The picked tests and the build run at each checkpoint and the end, the outside checks as `checks.quality-bar` says; at `every-task` also after 3d: `python3 <C>/scripts/outside_checks.py --depth-file
<W>/depth.json --base <base branch> --at task --task <id> --out <T>/outside.json --log <T>/outside.txt` (S14).

The inputs of a task, for every agent but the reviewer: the feature pages the task names and the `capability.md` beside
each (the refusal messages), `<arch>/DESIGN.md`, `<arch>/CONSTRAINTS.md`, and for a screen its source
(`<ux>/screens/<flow>.md` or `SCREENS.md`) and, for the builder, `<ux>/DESIGN-SYSTEM.md`. Never anything from
`<evidence>/eval/`, and never another task's unmerged tests.

**3a. Ask before starting (S9, S17).** A task whose section covers no criterion id (Covers `setup` is accepted) or names no
feature page: stop and ask (Step 4). An agent that finds the pages contradict each other or the design, or the design gives
no test command, hands it back as a question. A task that came with `approved`: say that line ("You approved this on <date>") and go to
3b, with `--input "the approved approach"=<T>/approach.md` for the builder of the code. Else, with `risk_words`: before any test,
`<S>/doubt-check.md` says what follows, at every value of `checks.doubt-check`: the builder (job `approach`) writes the approach and the page, or says "Not risky:"
with why, which you pass on as `--not-risky "<why>"` in 3e, with no stop. The yes comes before any test, in auto mode too (S9).

**A set-up task** (`"setup": true`) skips 3b to 3d. The builder (job `setup`) does it, you run each `setup_checks` line, then 3e (S12).

**3b. Red: the tests first (S3, S11).** At `separate`, start the `test-engineer`, job `tests`. It writes one test for each
criterion and each "Must never" line, each with the id of the line it checks (`<feature-id>/criterion-<n>` or
`<feature-id>/never-<n>`), and its `says` gives the count. Then check it:
`python3 <C>/scripts/run_checks.py --expect red --product <product> --criteria <fn-x:criterion-1,fn-x:never-1,...> --test-file <each test file it wrote> --out <T>/red.json`
A criterion with no test, or a test that does not fail: send exactly those back once, with `--plain <T>/red.json`. More
than three times as many tests as criteria: cut the fan-out, once. Still failing: stop and ask. A test that errors is red
only when its message shows the behaviour is missing (a module or function), never a typo of its own.
At `same` (S14), start the `code-builder`, job `tests-and-code`, with that red check in `--say` and the words "write the failing
tests first, run this until it passes, change no test after it, then write and tidy the code". No test writer starts.

**3c. Green: the code, in rounds (S4, S7).** At `separate`, start the `code-builder`, job `code`, with `--plain <T>/red.json`
(later `<T>/green.json`): never a test, its path or the test writer's answer. After each round, and at `same` after the
build, run only the task's tests and those of the files it touched (S10):
`python3 <C>/scripts/run_checks.py --product <product> --test-file <each file> --since-start <checkpoint>/build-work-task.json --skip-build --round <n> --tries <tries> --out <T>/green.json`
at `same` with `--since-red <T>/red.json`, which fails when a test changed since it was seen to fail. Exit 0: go on.
Exit 1: the next round goes to the builder (Step 2: woken or new), unless `stop_and_ask` is true; then stop and ask (S7).
Exit 2 (no test ran, or unreadable): stop and ask.

**3d. Tidy.** At `separate`, the builder again, job `tidy`, with the last result and `--say "tidy the code of this task
without changing what it does"`; then 3c's check once more. A tidy that turns a test red goes back once to be undone;
still red, stop and ask. At `same` the tidy was part of the build.

**3e. End the task: the guard, its own commit, the next one (S5, S6).** One call:
`python3 <C>/scripts/task_step.py finish --issue-dir <I> --task <id> [--auto] --message "<message>"`
The message is a conventional commit: `feat(<scope>): <task title>` (or `fix`, `refactor`), and a body naming each
criterion the task now meets; no trailer. The script wants the red and green results, runs the floor guard, ticks the
task, commits its own files alone and begins the next item. Exit 1 with `unplanned`: new files the plan does not name.
Run it again at once: `--made` names the ones in the `changed` of this task's agents, and `--leave` the others. Never
guess. Any other exit 1: show its `plain` line, which says what was committed, stop and ask, and never undo a finding by
hand. `guard: off`: say in the reply that it stays owed. Keep `outside_plan` and `left_out` for the reply. In one-task
mode, stop here (S1). In auto mode, go back to 3a with the next task and new agents.

## The checkpoint check: at a checkpoint, and once more before the run ends (S10)

`<at>` is `end` when the checkpoint is the last open item (`open_left` is 1) or the run closes (Step 5), else `checkpoint`.
1. `python3 <C>/scripts/outside_checks.py --depth-file <W>/depth.json --base <base branch> --at <at> --out
   <W>/outside-checks.json --log <W>/outside-checks.txt`: the rows of `<arch>/CONSTRAINTS.md` due now, on the change (S14).
2. `python3 <S>/pick_tests.py --depth-file <W>/depth.json --base <base branch> --at <at> --out <W>/test-scope.json` picks
   by `checks.test-scope` (say its `plain` line), then `python3 <C>/scripts/run_checks.py --product <product> --test-file
   <every test file> --scope-file <W>/test-scope.json --round 1 --tries <tries> --out <W>/bar.json`.
3. A failure goes to a `code-builder`, job `checkpoint`, with `--plain` of the answer that failed, as a round of 3c, and
   stops after the tries (S7).

## Step 4: Stop and ask

When a step above says so, leave the task unticked and uncommitted, add each question to `<I>/context/grounding-questions.md`,
below those that stand there, and show, by `_shared/asking-a-person.md`: which task, what happened, what was tried, and each choice with a proposed answer and
its basis, from what the scripts printed and the agents handed in. They answer, and the agent goes on (Step 2) or they run it again (S8).

## Step 5: Close the run (S13)

First the checkpoint check, when tasks were done since the last one (S10). A run that stopped to ask is not closed. Else, as `evidence`
says. `off`: write nothing; commit `<evidence>` when it holds a new approval.
- `summary`: `python3 <S>/run_check.py check --command build-work --issue-dir <I> --summary "<at most 100 words: the
  tasks, what was decided, what was seen and left alone, what is left open>"` writes the run record and checks the run.
  Not `ok`: do the step it names and run it again, else the run is **incomplete** and the reply says so.
- `full`: the status after each step (`mode`, `task`, `step`, `round`, `start_head`) and the run record, by `_shared/keeping-records.md`:
  the mode; each task done, with its commit, its tests (count against criteria) and rounds; each stop and why; each doubt, its findings and
  what was done with them; what the guard found; the builder's "seen, left alone" notes; files staged outside the plan; what is left open.

Commit `<evidence>` alone (`docs(runs): build-work run for <named>`, without "for" when `start` printed no `named`), never the status
file; with the code apart as `code-apart.md` says. Reply: what now works, which
tasks are done and left, what waits on them. With none left, `/merge-work` comes next: it reviews and lands the change.

## Boundaries

- Never weaken `<arch>/CONSTRAINTS.md`, skip or change a test so the code passes, or write a test or code yourself: when an
  agent fails, start it again, or say what failed.
- Never stage with `git add -A` or `git add .`; never push. Never open `<evidence>/eval/`.

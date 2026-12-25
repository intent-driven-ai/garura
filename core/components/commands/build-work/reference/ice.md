# build-work: intent, context, expectation

## Intent

Goal: turn the open tasks of an issue's task list into working, tested code, one task at a
time, so that each task ends with its tests passing, the build clean and one commit a person
can revert on its own. This is step 5 of doneness: developed and unit-tested.

Limits:
- The command holds the workflow: the steps, the stops and the checks. The test writer, the builder and the reviewer do the work.
- A task's tests are written, and seen to fail, before any of its code exists, at every depth.
- Whoever writes the code works from what the product must do and how it is designed, never from the hidden eval, and
  never from the tests unless checks.test-writer is `same` for the task, where one builder writes both, the tests first.
- The quality bar in `<arch>/CONSTRAINTS.md` is never lowered to make a task pass.
- Each task's commit holds only that task's files and its tick in `<specs>/todo.md`.
- When a task cannot be finished safely, the work stops and a person decides; it never pushes through.

Fails if:
- a task is ticked while a test fails or the build breaks;
- a commit holds work from two tasks, or work that was in the tree before the task began;
- the code-writing agent was handed a test file, a test's code or path, or anything from the
  issue's `<evidence>/eval/` folder;
- a task's diff skips or deletes a test, adds a suppression comment, leaves a stub, lowers a
  threshold or adds an exception, and the task was still committed;
- work that git revert cannot undo was done without the person's yes, or that page did not say whether anyone doubted it.

## Context

- Who runs it: a developer or a tech lead, after `shape-work` wrote `<specs>/plan.md` and
  `<specs>/todo.md` on the issue's branch and the person approved them.
- What it reads: what its scripts print and what its agents hand in. The agents read the task, the feature pages it
  names, `<arch>/DESIGN.md`, `<arch>/CONSTRAINTS.md`, the repository's code, and what the context gives their role.
- What nobody reads: `<evidence>/eval/`.
- What it writes: the code and tests of each task, one commit per task, the ticks in
  `<specs>/todo.md`, the run's status (local) and its run record (committed).
- Who works apart: the test writer (never sees the code reasoning), the code builder (never sees the tests) and, for
  risky work, the fresh-eyes reviewer (never told why the approach is right); the command alone composes them. Where checks.test-writer is `same` one builder builds the task.

## Expectation

- Scenario: S1 — the default command does the next open task and stops after that one task
- Scenario: S2 — auto mode starts only on a clean tree outside <specs> and after one approval, then does every open task in dependency order
- Scenario: S3 — a task's tests are written and each fails, for the reason the behaviour is missing, before any code is written
- Scenario: S4 — unless the task is light (S14), the builder receives the task, the feature pages, the design and the check result in plain words, never test code, a test path or the eval
- Scenario: S5 — each task ends in one commit that holds only its own files and its tick in <specs>/todo.md, made by the one call that also runs the guard and begins the next task; a file that looks like a secret stops it unprinted, a new file the plan does not name goes in only when the command says this task made it, what stays out is named, and a task with nothing but its tick to commit does not end
- Scenario: S6 — the floor guard stops a task whose diff makes any of the five weakening moves, before it is ticked or committed; with checks.quality-guard off it does not run, and the reply says it stays owed
- Scenario: S7 — a task whose tests still fail, or whose build still breaks, after build-work.tries rounds stops and asks the person
- Scenario: S8 — a new run resumes from the next open task, not from the start, and a task begun again after a stop still owns its half-done files; a risky task whose approach the person approved in an earlier run says "You approved this on <date>" and goes straight to its tests, while the approach, its contract, the task's block, its feature pages and what a revert leaves behind are word for word what was approved, on the same computer; a yes to another task, issue or command never counts
- Scenario: S9 — an ambiguous task, a high-risk task or one git revert cannot undo stops and asks before any code
- Scenario: S10 — per task only the task's own new tests and the tests of the files it touched run, and the command's green run is the proof the task's commit rests on, never the builder's own; at a checkpoint in the middle of the run the tests checks.test-scope picks run: at checkpoint (light and standard) those of what changed since the last ticked checkpoint, at branch (deep) those of what changed since the base branch; at the plan's last checkpoint, and when the run closes early, those of what changed since the base branch at every depth; at full or with --rc the whole suite, and the whole suite, said so, when they cannot be narrowed; the build runs at every checkpoint; a checkpoint is ticked only when what ran passed after the last commit of the work; where the design says the test files run apart, they start one at a time and one more is added only while the load is under 70% of the cores and 30% of memory is free, and a file that fails only beside others is run again alone and reported; otherwise they run in one call
- Scenario: S11 — the test writer writes one test for each criterion and each Must-never line, an edge case only where the design names a boundary, and reports its count against the criteria; the red check warns when a task's new tests are more than three times its criteria; at checks.test-level unit (light and standard) a test of an acceptance criterion calls the smallest piece of code DESIGN.md names for it, and goes through the product's interface when the design names none; at interface (deep) every test goes through the interface; a Must-never test goes through the interface at every level
- Scenario: S12 — a task whose Covers is `setup` is built without asking: its check is the task's own Check line, there is no red test step, and it is done when that check passes and the floor guard is clean
- Scenario: S13 — at summary and full, a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off. The run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in <evidence>/approvals.md at each
- Scenario: S14 — one script decides the settings for each task, never prose: where checks.test-writer is same (light) one builder agent, on the builder's model, writes the failing tests, sees them fail and then writes the code, and no test writer starts; where it is separate the writer and the builder are apart; checks.quality-bar says when the checks outside the tests run: at end (light) once, before the run ends; at checkpoint (standard) at each checkpoint; at every-task (deep) after every task too; at basic the types and secrets rows at each checkpoint; a row of CONSTRAINTS.md whose Runs at names a cadence for the depth runs only when that cadence is due, and a row that runs at review or in CI is left out and named; at light a risky task gets the standard values; a value the person set wins
- Scenario: S15 — with human.build-work on, the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is
- Scenario: S16 — the test writer, the builder and the reviewer each ask the context for what their role must know and hand in one short JSON, no part of the command names a page of the context, no gatherer starts, and at summary and full the run proves who asked and that each one handed in
- Scenario: S18 — a task is one job of its builder: after each step in the middle of it the builder writes its handoff and hands in mid-job, and is woken for the next step while its own wake setting allows, else a new one starts from the files; only the end of the task is done, an agent that handed in done is never woken, and a new task gets a new builder; one that needs a person's answer writes its handoff first, the command asks, and the answer reaches the agent as data, never the chat
- Scenario: S17 — with checks.doubt-check on once (standard) or twice (deep) a risky task has its approach written by its builder in three to five sentences with the contract it must meet, and a fresh-eyes reviewer that gets those and never a claim that it is right; on twice a second, new one reads the approach after what the first found was handled, also when nothing changed, and is never told what that was; then one stop, in auto mode too, whose page shows the approach, what each look found and what changed; no code comes before the yes, the task does not end without it, and words that do not mean risk are cleared with a reason; with it off (light) the stop stays, says that nobody doubted the approach, and the yes is recorded with no findings to wait for; an approach that changed after its yes is doubted anew and asked again, on a page where the script says when the person said yes, what it was then and what it is now, and the task never ends on the old yes, with the check on or off
- Scenario: S19 — a typed #n that differs from the issue number in the branch's name stops the run before anything is read or written, naming both; on the default branch or a branch whose name holds no number, the typed issue is used
- Scenario: S20 — with the code in repositories of its own, a run builds only the tasks of its own repository, in a copy cut from the newest base; a task that rests on one of another repository waits until that is done; the code is committed in the copy and the tick in Garura's home, and nothing of Garura goes into the team's repository

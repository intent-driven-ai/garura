# Capability: Build the tasks of the branch's issue test first, one commit per task

Serves: bi-8, bi-9, bi-10, bi-11, bi-12, bi-13

/shape-work's tasks for the branch's issue become tested code one at a time, one commit each, nonstop [15] [16].

**For:** a developer or tech lead, after plan approval [2].
**Out:** planning, fixing a reported defect, review, merge, the hidden eval [2].
**Never:** opens the hidden eval; lowers the bar or changes a test to pass; writes code itself; stages all files; pushes [3].

## Rules

- A task runs its own tests, its files' tests and the floor guard; the full suite, build and bar at checkpoints and the end [4] (proven by [5]).
- One script decides each setting per task; a risky task at light gets standard values [6].
- A stop leaves the task unticked and uncommitted [7].
- Its roles ask the context tool for the issue's, the project's, then Phoenix context [8] [9] [10].

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Build the issue's tasks | developer, tech lead | product, issue, depth | each task of the issue, committed in turn | no task list: "build-work could not start."; the files disagree: "<plan> and <list> disagree: <where>"; nothing can start: "Nothing can start: <task> waits on <tasks>."; changes nobody committed: "these files hold changes nobody committed: <files>" |
| Check the tests fail | the product | tests, criteria | red result | a line with no test: "<line> has no test"; a test that passes: "<line> has a test that does not fail" |
| Check the code | the product | tests | green result | the last try fails: no message, because Garura asks; no test ran: "the test command ran no test"; no test command: "no test command" |
| Doubt the approach | the product | approach | findings | wrong shape: "No doubt was asked for: <why>." |
| End the task | the product | message, files made | one commit | no red: "no failing test was seen for task <n>"; not green: "the tests of task <n> do not pass"; a test changed: "a test of task <n> changed after it failed"; bar failed: "the full quality bar did not pass"; weakened bar: "the floor guard found a weakened quality bar"; guard cannot run: "the floor guard could not run"; no yes: "no one said yes to its approach"; changed since the yes: "You said yes on <date>. Then: <old>. Now: <new>."; mixed file: "<file> held changes before the task"; unplanned file: "these new files are not in the plan"; only its tick: "task <n> has nothing to commit but its tick"; a secret: "<file> looks like a secret"; bad message: "the message must start with a conventional subject"; git refuses: "git refused the commit" |
| End a checkpoint | the product | message | its tick | checks missing: "the checkpoint's checks did not pass"; checks old: "the checkpoint's checks are older than the last commit"; a tool is missing: "not run (its tool is not installed)" |

Messages shortened from the code; a task's stop starts "Stopped, with nothing ticked or committed: " [7] [11] [12] [13] [14] [17].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [2] document: garura:core/components/commands/build-work/reference/ice.md:5-38
- [3] code: garura:core/components/commands/build-work/SKILL.md:146-150
- [4] code: garura:core/components/commands/build-work/SKILL.md:63-66
- [5] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:157-171
- [6] code: garura:core/components/commands/_shared/depth.py:12-14
- [7] code: garura:core/components/commands/build-work/scripts/task_step.py:297-299
- [8] code: garura:core/components/commands/_shared/handoff.py:316-342
- [9] code: garura:core/tools/context/context.py:38-42
- [10] document: answers-c3-2026-12-16.md:1
- [11] code: garura:core/components/commands/build-work/scripts/run_checks.py:412-453
- [12] code: garura:core/components/commands/_shared/doubt.py:143-149
- [13] code: garura:core/components/commands/build-work/scripts/outside_checks.py:75-101
- [14] code: garura:core/components/commands/_shared/run_check.py:423-428
- [15] document: answers-c5-2026-12-17.md:1-2
- [16] code: garura:core/components/commands/build-work/SKILL.md:22-24
- [17] person: statement-2026-12-25-approved-risk.md:15, 17, 23

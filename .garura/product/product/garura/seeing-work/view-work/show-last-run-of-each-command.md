# Feature: Show the last run of each command

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
The view names when each command last ran on the issue and a step it left mid-way, and says so when a run kept no record.

## Context
- Who: the product, a script, for the person who typed /view-work [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: what a run did.

## Expectation
- What the person sees and enters: under "Last run of each command:", each command that ran, with its time; "none yet." when none ran [2].
- When it is refused:
  - Read a command's status > it cannot be read
- What the product keeps: nothing [3] [4].
- What it sends: nothing.
- Rules:
  - A run record's name gives its command and its time; the newest of each command wins [3] (proven by [5]).
  - Records are read here and on the issue's branch [6].
  - A step left mid-way prints beside the run: "(status: step 3)" [2] (proven by [7]).
  - A run with evidence off says it kept no record, and when it started [4] [8] (proven by [9]).
  - A status with no run record prints "no run record (status: step <n>)" [10].
- Acceptance criteria:
  - Given records of build-work at 0900 on 1 and 2 December, when viewed, then build-work shows the one of 2 December [3] (proven by [5])
  - Given a status of build-work at step 3, when viewed, then its line ends "(status: step 3)" [2] (proven by [7])
  - Given a shape-work run with evidence off, when viewed, then its line says it kept no record [8] (proven by [9])
  - Must never: a command that never ran is listed [3] (proven by [5])
  - Must never: a run with evidence off reads as never started [8] (proven by [9])
- Example: #42 ran shape-work on 9 December and build-work on 10 December, left at step 3; the view prints both.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/view-work/SKILL.md:35-41
- [2] code: garura:core/components/commands/view-work/scripts/view.py:452-458
- [3] code: garura:core/components/commands/view-work/scripts/view.py:144-151
- [4] code: garura:core/components/commands/view-work/scripts/view.py:271-282
- [5] test: garura:core/components/commands/view-work/scripts/test_view.py:228-232
- [6] code: garura:core/components/commands/view-work/scripts/view.py:311-314
- [7] test: garura:core/components/commands/view-work/scripts/test_view.py:288-306
- [8] code: garura:core/components/commands/view-work/scripts/view.py:459-461
- [9] test: garura:core/components/commands/view-work/scripts/test_view.py:308-316
- [10] code: garura:core/components/commands/view-work/scripts/view.py:462-463

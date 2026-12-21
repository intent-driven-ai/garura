# Feature: Find a weakened quality bar in the change

Serves: bi-8, bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
A script reads the whole change for each way the quality bar can be lowered, so a weakened bar blocks the merge unless a person accepts it for a time.

## Context
- Who: the product, on the whole change from its merge base [1].
- Depends on: none.
- Read first: the capability's rules; Stop a task that weakens the quality bar, in building.
- Out of scope: putting the bar back, which /fix-work does.

## Expectation
- What the person sees and enters: under "The quality bar was weakened", each place and the move it made [2].
- When it is refused:
  - Decide the verdict > guard
- What the product keeps: the guard's answer, as in building [3].
- What it sends: nothing.
- Rules:
  - The moves are: a lowered threshold, an easier test, a silenced checker, unfinished work, and a new exception to the quality bar [2] (proven by [4]).
  - Each hit is Required, and joins a reviewer's finding about the same lowered bar or the same deleted tests [2] [5] (proven by [6]).
  - With the quality guard set off the guard does not run, and the comment says nobody looked and it stays owed [1] [7] (proven by [8]).
- Acceptance criteria:
  - Given a change that silences a checker, when the verdict is decided, then changes are requested [5] (proven by [9])
  - Given the quality guard off, when the comment is written, then it says nobody looked for a weakened bar [7] (proven by [8])
  - Must never: a guard that could not run is read as clean [5] (proven by [10])
  - Must never: a weakened bar is accepted with no day it ends [11] (proven by [12])
- Example: a change lowers the coverage floor from 80 to 70; the guard reports it, and the review asks for changes.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:68-70
- [2] code: garura:core/components/commands/review-work/scripts/merge_findings.py:99-101
- [3] code: garura:core/components/commands/_shared/floor_guard.py:30-37
- [4] test: garura:core/components/commands/_shared/test_floor_guard.py:62-147
- [5] code: garura:core/components/commands/review-work/scripts/merge_findings.py:281-289
- [6] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:510-527
- [7] code: garura:core/components/commands/_shared/review_record.py:38-39
- [8] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:115-127
- [9] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:173-179
- [10] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:542-546
- [11] code: garura:core/components/commands/_shared/accept_findings.py:99-104
- [12] test: garura:core/components/commands/_shared/test_accept_findings.py:103-111

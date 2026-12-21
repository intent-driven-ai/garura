# Feature: Fix the cause inside the named scope

Serves: bi-14, bi-11, bi-8   ·   Stage: confirmed - 2026-12-21

## Intent
A builder who never sees the tests changes only the scope's files until every check passes, within its rounds, so the fix removes the cause and breaks nothing.

## Context
- Who: the builder; the product runs every check [1] [2].
- Depends on: none.
- Read first: the capability's rules; Show the defect with a test that fails first.
- Out of scope: the test.

## Expectation
- What the person sees and enters: nothing, unless the rounds run out.
- When it is refused:
  - Check the fix > outside scope
  - Check the fix > test changed
  - Check the fix > tests fail
- What the product keeps: the green, scope, floor and suite results [2].
- What it sends: nothing.
- Rules:
  - The builder gets its part, the feature page and the design; never a test, its path, its command or a log [1].
  - The checks run in order: the defect's test, the scope, the floor guard unless it is off, then owed, and the full suite [2] (proven by [3] [4]).
  - At most fix-work.tries rounds, 3 by default; then it stops and asks, the last try left uncommitted [1] [5] (proven by [6]).
  - When all pass, the builder may tidy once, and the checks run again [2].
  - The task list may change only by a tick [7] (proven by [8]).
- Acceptance criteria:
  - Given a fix inside its scope, when checked, then the scope passes [7] (proven by [9])
  - Given a file outside the scope changed, when checked, then it is refused [7] (proven by [10])
  - Given a run of zero tests, when checked, then it is no pass [11] (proven by [3])
  - Must never: the builder changes a test after it failed [7] (proven by [12])
  - Must never: the model, the design or the quality bar changes [7] (proven by [13])
- Example: the builder makes each code count once; the test and the suite pass.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:95-101
- [2] code: garura:core/components/commands/fix-work/SKILL.md:103-113
- [3] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:348-361
- [4] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:449-460
- [5] code: garura:core/components/commands/fix-work/scripts/fix_run.py:131-140
- [6] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:509-517
- [7] code: garura:core/components/commands/fix-work/scripts/check_scope.py:15-21
- [8] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:425-430
- [9] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:372-381
- [10] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:382-390
- [11] code: garura:core/components/commands/fix-work/scripts/run_tests.py:58-66
- [12] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:408-417
- [13] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:399-407

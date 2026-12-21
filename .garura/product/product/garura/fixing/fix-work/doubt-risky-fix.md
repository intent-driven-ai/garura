# Feature: Doubt the approach to a risky fix before its test

Serves: bi-13   ·   Stage: confirmed - 2026-12-21

## Intent
Before any test of a risky fix, the analyst writes the approach, fresh eyes doubt it and the person says yes once, so a fix a revert may not undo never starts unseen.

## Context
- Who: the defect analyst writes; a fresh-eyes reviewer doubts; the person says yes [1].
- Depends on: none.
- Read first: Find the root cause of a defect.
- Out of scope: a risky task of a plan.

## Expectation
- What the person sees and enters: one page with the cause, the scope, the approach and what each look found, or that nobody looked; an explicit yes [1].
- When it is refused:
  - Check the fix > no yes
- What the product keeps: the risky words, what a revert leaves, the approach, each look's findings, the yes or why it is not risky [2] [3].
- What it sends: nothing.
- Rules:
  - The risky words are read from the report, the builder's part and the scope's files [2] (proven by [4]).
  - Looks: none at light, one at standard, two at deep, each a new reviewer [5] (proven by [6]).
  - The page is the only stop, also with the fix's stop off [1] (proven by [7]).
  - With the check off, as at light, nothing is doubted and no yes is asked [8] (proven by [9]).
- Acceptance criteria:
  - Given a report that a payment was refunded, when the analysis is checked, then it is risky [2] (proven by [4])
  - Given a risky fix with no yes, when the fix is checked, then it is refused [3] (proven by [10])
  - Given deep, when the approach is doubted, then two new reviewers look [5] (proven by [6])
  - Must never: the yes is recorded before the doubt [1] (proven by [11])
  - Must never: the second reviewer is told what the first found [12] (proven by [13])
- Example: a fix deletes duplicate refunds; the reviewer asks about paid ones; the approach keeps them.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:69-75
- [2] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:11-14
- [3] code: garura:core/components/commands/fix-work/scripts/check_scope.py:28-29
- [4] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:291-299
- [5] code: garura:core/config.yaml:101-106
- [6] test: garura:core/components/commands/fix-work/scripts/test_run_manifest.py:163-169
- [7] test: garura:core/components/commands/fix-work/scripts/test_run_manifest.py:171-181
- [8] code: garura:core/components/commands/_shared/doubt.py:9-12
- [9] test: garura:core/components/commands/_shared/test_doubt.py:177-188
- [10] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:300-311
- [11] test: garura:core/components/commands/fix-work/scripts/test_run_manifest.py:159-161
- [12] code: garura:core/components/commands/_shared/doubt.py:14-21
- [13] test: garura:core/components/commands/_shared/test_doubt.py:117-128

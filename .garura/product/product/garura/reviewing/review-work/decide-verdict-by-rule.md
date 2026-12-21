# Feature: Decide the verdict by rule

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
One written rule turns the findings into the verdict, so the same findings always give the same verdict and no verdict is given on a missing report.

## Context
- Who: the product, a script; never the command or a reviewer [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: posting it.

## Expectation
- What the person sees and enters: "Review: approved", or "Review: changes requested" with why, then the must-fix findings, the weakened bar, the criteria with no test, the accepted ones, then the Optional and the Nit, worst first [2].
- When it is refused:
  - Decide the verdict > missing
  - Decide the verdict > earlier
  - Decide the verdict > label
  - Decide the verdict > guard
  - Decide the verdict > stopped
- What the product keeps: the verdict, its reasons, the counts of each label, the must-fix ids, the criteria with no test, and the commit and depth it was given at [3].
- What it sends: nothing.
- Rules:
  - Changes are requested when a Critical or Required finding, a weakened bar or a criterion with no test stands that no person accepted; else it is approved [4] (proven by [5] [6]).
  - Each finding gets an id, F1, F2, that means the same finding in every later review of the pull request [7] (proven by [8]).
  - With changes requested, each must-fix finding offers two ways on: fix it with /fix-work, or accept it with a reason [9] (proven by [10]).
- Acceptance criteria:
  - Given clean reports, when decided, then the verdict is approve [4] (proven by [5])
  - Given one Required finding, when decided, then changes are requested [4] (proven by [6])
  - Given findings of every label, when written, then they show worst first [2] (proven by [11])
  - Must never: a verdict is given while a reviewer's report is missing [7] (proven by [12])
  - Must never: the verdict is written or changed by hand [1] (not proven by a test)
- Example: one Required finding and two Nits give "changes requested: 1 problem must be fixed".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:98-103
- [2] code: garura:core/components/commands/review-work/scripts/merge_findings.py:641-691
- [3] code: garura:core/components/commands/review-work/scripts/merge_findings.py:806-809
- [4] code: garura:core/components/commands/review-work/scripts/merge_findings.py:472-484
- [5] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:149-155
- [6] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:156-162
- [7] code: garura:core/components/commands/review-work/scripts/merge_findings.py:59-64
- [8] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:369-377
- [9] code: garura:core/components/commands/review-work/scripts/merge_findings.py:673-682
- [10] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:361-368
- [11] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:378-385
- [12] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:535-541

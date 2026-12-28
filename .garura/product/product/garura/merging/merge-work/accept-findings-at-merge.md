# Feature: Accept findings by name at the merge

Serves: bi-45   ·   Stage: confirmed - 2026-12-21

## Intent
A person who lands the change with its must-fix findings as they are names each one with a reason on the merge page, and they stay owed.

## Context
- Who: a developer or a tech lead types it at the page [1].
- Depends on: none.
- Read first: bi-44; Show the findings to a person for their review.
- Out of scope: a failing check or a conflict, which nobody accepts.

## Expectation
- What the person sees and enters: "accept F1, F2 because <why>", and "until <date>" when one needs an end date [1] (proven by [2]).
- When it is refused:
  - Accept findings at the merge > refused
  - Approve the merge > approved alone
- What the product keeps: the acceptance, on the pull request and in the issue's record of accepted findings [1].
- What it sends: one comment on the pull request [1].
- Rules:
  - "Approved" or "yes" alone accepts nothing; nobody fills in an id or a reason for the person [1] (proven by [3]).
  - Then the checks are waited for and checked again; it merges only when that check finds it ready, and a finding left must be fixed or accepted too [1].
  - Accepted findings stay owed, in /view-work and at the sign-off; a quality guard that was off is owed too [4] (proven by [5] [6]).
  - An acceptance past its end date blocks again [4] (proven by [7]).
- Acceptance criteria:
  - Given F1 and F2 accepted with a reason, when checked, then the change is ready and both are owed [4] (proven by [5])
  - Given a guard that was off, when checked, then it is owed and blocks nothing [4] (proven by [6])
  - Must never: an acceptance only in a file of the branch, or from someone who may not write, counts [8] (proven by [9])
  - Must never: a plain "approved" accepts a finding [1] (proven by [3])
- Example: at #42's page the person types "accept F2 because the old report goes next month"; it lands with F2 owed.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/merge-work/SKILL.md:86-95
- [2] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:779-791
- [3] test: garura:core/components/commands/merge-work/scripts/test_run_manifest.py:25-42
- [4] code: garura:core/components/commands/merge-work/scripts/ready_check.py:25-29
- [5] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:348-356
- [6] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:357-362
- [7] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:372-375
- [8] code: garura:core/components/commands/merge-work/scripts/ready_check.py:228-229
- [9] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:426-436

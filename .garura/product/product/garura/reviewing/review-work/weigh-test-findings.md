# Feature: Make a missing test must-fix only for a promised criterion

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
A finding that a test is missing or weak blocks the merge only when it names a promised criterion that no test would catch breaking, so the review asks for the tests the work owes and no others.

## Context
- Who: the product, over the reviewers' findings and the coverage reviewer's criteria [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: writing the test, which /fix-work does.

## Expectation
- What the person sees and enters: a finding made Optional says why: "Not a must-fix: ..." [2].
- When it is refused: never.
- What the product keeps: nothing of its own.
- What it sends: nothing.
- Rules:
  - A promised criterion is one the tasks of this review cover; it is covered only when the coverage reviewer says so [1] [3].
  - A criterion no test covers, that no reviewer wrote about, becomes its own Required finding: "no test would fail if this stopped being true" [4] (proven by [5]).
  - A failing or broken test suite is a defect, not a weak test [6] (proven by [7]).
  - At light, with no risky task, no one compares the criteria with the tests, and the comment says so [8].
- Acceptance criteria:
  - Given a test finding that names no criterion, when weighed, then it is Optional [2] (proven by [9])
  - Given a test finding for a promised criterion no test covers, when weighed, then it is Required [2] (proven by [10])
  - Given a criterion the coverage reviewer calls covered, when weighed, then its test finding is Optional [2] (proven by [11])
  - Must never: a defect whose words mention tests is made Optional [6] (proven by [7])
  - Must never: a coverage finding with no criterion blocks the merge, even when called Critical [2] (proven by [12])
- Example: "add a test for the empty basket" names no criterion of the refund work, so it shows under "Worth doing".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/scripts/merge_findings.py:49-51
- [2] code: garura:core/components/commands/review-work/scripts/merge_findings.py:202-218
- [3] code: garura:core/components/commands/review-work/scripts/merge_findings.py:292-299
- [4] code: garura:core/components/commands/review-work/scripts/merge_findings.py:466-469
- [5] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:180-187
- [6] code: garura:core/components/commands/review-work/scripts/merge_findings.py:192-199
- [7] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:256-263
- [8] code: garura:core/components/commands/review-work/scripts/merge_findings.py:609-617
- [9] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:225-230
- [10] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:231-239
- [11] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:240-248
- [12] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:249-255

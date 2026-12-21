# Feature: Start as many reviewers as the depth asks

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
How many reviewers read the change follows one setting decided by a script, so a light run stays light and risky work still gets the standard review.

## Context
- Who: the product, from the run's depth and the project's settings [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: what each reviewer finds.

## Expectation
- What the person sees and enters: the last line of the comment says who read the change, and what nobody looked at [2].
- When it is refused:
  - Check the models > same
  - Check the models > second
- What the product keeps: nothing of its own.
- What it sends: nothing.
- Rules:
  - The number of reviewers is 1 at light (the code reviewer), 3 at standard (with a security auditor and a coverage reviewer), 4 at deep (with a second code reviewer on a third model, whose own verdict is named); a value a person set wins [3] [1] (proven by [4] [5]).
  - At light, a task that touches sign-in, permissions, secrets, money, deletion, or health or identity records gets the security auditor and the coverage reviewer, who read that task alone [6] [13] (proven by [7]).
  - How hard each reviewer thinks follows the depth: low, medium, high [3].
  - The reviewers run on the reviewer's model, never the builder's; the second reviewer's model is neither [8] (proven by [9] [10]).
- Acceptance criteria:
  - Given light, when the verdict is decided, then only the code reviewer's report is needed and the comment says no one compared each promised behaviour with a test [2] (proven by [11])
  - Given deep, when the verdict is decided, then the second reviewer's report is needed [1] (proven by [5])
  - Must never: the reviewers run on the builder's model [8] (proven by [9])
  - Must never: a reviewer is woken again; a later review starts new ones [12] (not proven by a test)
- Example: at light a task touching card payments gets the security auditor too; the comment says it read only task 3.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/scripts/merge_findings.py:18-23
- [2] code: garura:core/components/commands/review-work/scripts/merge_findings.py:609-623
- [3] code: garura:core/config.yaml:74-80
- [4] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:128-134
- [5] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:135-148
- [6] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:35-38
- [7] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:105-114
- [8] code: garura:core/components/commands/review-work/scripts/merge_findings.py:15-16
- [9] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:552-561
- [10] test: garura:core/components/commands/review-work/scripts/test_review_run.py:82-89
- [11] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:74-82
- [12] code: garura:core/components/commands/review-work/SKILL.md:74-75
- [13] code: garura:core/config.yaml:51-53

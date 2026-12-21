# Feature: Review again only what changed since the last verdict

Serves: bi-15, bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
A second review checks the last verdict's must-fix findings and the lines changed since, so a review settles and does not start over.

## Context
- Who: a developer or a tech lead types /review-work again, often after /fix-work [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: fixing the findings.

## Expectation
- What the person sees and enters: "Since the last review": what is fixed, not fixed and new, by id [2].
- When it is refused:
  - Hand over the change > nothing new
- What the product keeps: the last verdict's commit, depth, findings and criteria, read from its comment on the pull request, else from the run's status [3] (proven by [4]).
- What it sends: nothing.
- Rules:
  - The reviewers get the last must-fix findings no one accepted, those not to raise again, the lines changed since, and the criteria an earlier finding names or that are new [3] (proven by [5]).
  - An earlier finding is fixed only when every reviewer who answered says so, the guard no longer finds it, or its criterion now has a test; with no answer it is not fixed [6] (proven by [7] [8] [9]).
  - A new finding on unchanged lines is Optional, marked missed last time, unless it is Critical [6] (proven by [10]).
  - A review deeper than the last, or a rewritten history, reads the whole change again and says so; every finding keeps its id [3] (proven by [11]).
- Acceptance criteria:
  - Given every earlier finding fixed, when reviewed again, then it approves [6] (proven by [12])
  - Given a finding no reviewer answered, when reviewed again, then it is not fixed [6] (proven by [8])
  - Must never: an accepted finding is raised again [6] (proven by [13])
  - Must never: an earlier finding reported again counts as new [6] (proven by [14])
- Example: after a fix, the second review says F1 fixed, F2 not fixed, nothing new.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:131-134
- [2] code: garura:core/components/commands/review-work/scripts/merge_findings.py:626-638
- [3] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:21-33
- [4] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:225-232
- [5] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:151-167
- [6] code: garura:core/components/commands/review-work/scripts/merge_findings.py:52-57
- [7] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:284-293
- [8] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:298-302
- [9] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:339-350
- [10] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:303-313
- [11] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:181-196
- [12] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:294-297
- [13] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:351-360
- [14] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:333-338

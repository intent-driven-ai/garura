# Feature: Post the verdict once, and never merge

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
The verdict goes on the pull request as one comment for each commit, so readers find one answer, and the review never merges the change.

## Context
- Who: the product, after the verdict and the person's stop [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: merging, which is /merge-work, a person's act.

## Expectation
- What the person sees and enters: the comment on the pull request, ending "This review never merges the change; a person merges it."; the reply gives the verdict, the worst problem first, and the pull request's address [2] [3].
- When it is refused:
  - Post the verdict > posted
  - Post the verdict > host refused
  - Keep the records > a secret
- What the product keeps: for each commit posted for, the pull request, the depth and when; the last verdict's findings [4].
- What it sends: the comment, through the host's own way of commenting, or into the project's file of the pull request when there is no host [4] (proven by [5] [6]).
- Rules:
  - A rerun on the same commit posts nothing, unless it went deeper than the one posted [4] (proven by [7] [8]).
  - A post that failed is not remembered [4] (proven by [9]).
  - Then the run's records alone are committed, "docs(runs): review-work run for #<n>", and the branch pushed, never with force [10] (proven by [11]).
- Acceptance criteria:
  - Given a verdict, when posted, then one comment is on the pull request [4] (proven by [7])
  - Given a deeper review of the same commit, when posted, then it is posted too [4] (proven by [8])
  - Must never: the same commit gets two comments at one depth [4] (proven by [7])
  - Must never: the review merges, approves or closes the pull request [12] (proven by [13])
- Example: commit 3f2a1b9c of #42 gets one "changes requested" comment; a rerun at the same depth posts nothing.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:112-115
- [2] code: garura:core/components/commands/review-work/scripts/merge_findings.py:705-706
- [3] code: garura:core/components/commands/review-work/SKILL.md:131-134
- [4] code: garura:core/components/commands/review-work/scripts/merge_findings.py:66-69
- [5] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:582-589
- [6] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:590-604
- [7] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:562-574
- [8] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:575-581
- [9] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:605-610
- [10] code: garura:core/components/commands/review-work/scripts/review_run.py:21-23
- [11] test: garura:core/components/commands/review-work/scripts/test_review_run.py:121-137
- [12] history: garura:a6d0b21f:core/components/commands/review-work/SKILL.md:146-150
- [13] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:611-620

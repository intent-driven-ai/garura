# Feature: Pick the review findings to fix

Serves: bi-15   ·   Stage: confirmed - 2026-12-21

## Intent
The person's words name the review findings to fix, and each is fixed in a run of its own on the pull request's own branch, so the next review finds it there.

## Context
- Who: a developer types /fix-work with ids, all, or words [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the review and its verdict.

## Expectation
- What the person sees and enters: the findings taken; for each, what was wrong, what holds now and how it was proved [1] [2].
- When it is refused:
  - Fix a review finding > no pull request
  - Fix a review finding > unknown
  - Fix a review finding > fixed
  - Fix a review finding > accepted
  - Fix a review finding > wrong branch
  - Fix a review finding > not clean
- What the product keeps: each finding's report in the reviewer's words, its kind and its start commit [3].
- What it sends: nothing.
- Rules:
  - The last verdict of the branch's pull request, else the issue's, is read [3].
  - "all", "fix it" or the issue's number mean every must-fix finding still open; words that fit no finding are a defect of its own; words that fit two are asked about [3] (proven by [4] [5] [6]).
  - The kind: bar when the floor guard found it, test when a test is missing or weak, else behaviour; the proof may change it [3] [7].
  - On another branch, a clean tree switches to it; no branch is cut and no issue filed [7].
- Acceptance criteria:
  - Given "--finding F2,F1", when picked, then F2 and F1 are taken [3] (proven by [4])
  - Given a finding already fixed or accepted, when picked, then nothing starts [3] (proven by [8])
  - Given no open pull request, when an id is named, then it is refused [3] (proven by [9])
  - Must never: a finding is fixed off the pull request's own branch [3] (proven by [10])
  - Must never: a refused pick changes anything [3] (proven by [8])
- Example: "fix the refund paid twice" takes F1.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:37-41
- [2] code: garura:core/components/commands/fix-work/reference/findings.md:82-84
- [3] code: garura:core/components/commands/fix-work/scripts/findings.py:8-24
- [4] test: garura:core/components/commands/fix-work/scripts/test_findings.py:121-127
- [5] test: garura:core/components/commands/fix-work/scripts/test_findings.py:128-131
- [6] test: garura:core/components/commands/fix-work/scripts/test_findings.py:163-167
- [7] code: garura:core/components/commands/fix-work/reference/findings.md:9-27
- [8] test: garura:core/components/commands/fix-work/scripts/test_findings.py:141-155
- [9] test: garura:core/components/commands/fix-work/scripts/test_findings.py:156-162
- [10] test: garura:core/components/commands/fix-work/scripts/test_findings.py:132-140

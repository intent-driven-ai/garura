# Feature: Review the change in fresh contexts, apart

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
Each reviewer reads the change on its own and hands in its findings, labelled by how much they matter, so no reviewer's view shapes another's.

## Context
- Who: a code reviewer, a security auditor and a coverage reviewer, each a new agent that did not write the change [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: joining their findings and the verdict.

## Expectation
- What the person sees and enters: nothing until the verdict.
- When it is refused:
  - Decide the verdict > stopped
  - Decide the verdict > earlier
  - Decide the verdict > label
- What the product keeps: each reviewer's report: its findings, each with a label, a place, what is wrong and the fix; for the coverage reviewer, each criterion and whether a test covers it; for the scan's matches, whether each is real [2] [3].
- What it sends: nothing.
- Rules:
  - The code reviewer and the coverage reviewer label a finding Critical, Required, Optional or Nit; the security auditor's Critical stays Critical, High becomes Required, Medium Optional and Low Nit [3] (proven by [4]).
  - Of the standards the capability lists, today the code reviewer judges engineering, security and performance against the design, and nobody accessibility [9] [10].
  - Each reviewer hands its findings in itself, as one thin form, which a script turns into its report [2] (proven by [5]).
  - A reviewer that handed in nothing is started once more, new; then its report stays missing [1].
- Acceptance criteria:
  - Given three forms handed in, when read, then each becomes its reviewer's report and the verdict is decided by rule [2] (proven by [5])
  - Given a reviewer that stopped, when read, then there is no verdict and it is named [2] (proven by [6])
  - Must never: a form of an earlier review is read as this one's [2] (proven by [6] [7])
  - Must never: a reviewer gets the self-review, the pull request's text, a commit message or another's answer [1] (proven by [8])
- Example: the security auditor reports a High finding, "anyone can read another patient's notes"; the comment shows it Required, with how an attacker uses it.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:72-86
- [2] code: garura:core/components/commands/review-work/scripts/review_run.py:13-17
- [3] code: garura:core/components/commands/review-work/scripts/merge_findings.py:24-34
- [4] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:163-172
- [5] test: garura:core/components/commands/review-work/scripts/test_review_run.py:71-81
- [6] test: garura:core/components/commands/review-work/scripts/test_review_run.py:90-107
- [7] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:83-104
- [8] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:79-102
- [9] code: garura:core/components/agents/code-reviewer.md:22-26
- [10] code: garura:core/components/agents/code-reviewer.md:51-63

# Feature: Review a fix that has no plan

Recommended: R91, from a document

Serves: bi-16   ·   Stage: proposed

## Intent
A fix with no plan is reviewed like other work, held to the promise it broke and the defect as reported [1] [3].

## Context
- Who: a developer or a tech lead, on a fix's branch.
- Depends on: A61.
- Read first: the capability's rules; fn-open-one-pull-request; fn-hand-reviewers-the-change.
- Out of scope: fixing; merging.

## Expectation
- What the person sees and enters: /review-work, with or without the issue; then the request's address and verdict.
- When it is refused:
  - Review the work > no issue
  - Review the work > not clean
  - Review the work > nothing ahead
  - Review the work > on the base
- What the product keeps: the pull request and what a reviewer receives, as DATA.md says.
- What it sends: the pull request. Title: what the fix's commit says now works, with the issue's id where it means something [3]. Text: from its commits and the broken promise [1].
- Rules:
  - It holds in one folder too [1].
  - This capability's pages hold, except where they ask for a plan or task list (A61).
  - The request closes or names the issue as any request does [3].
  - The broken promise is the feature and criterion the analysis of /fix-work names [3].
  - Reviewers get it, with its page, as the one criterion claimed; the coverage reviewer and missing-test rule use it [3].
  - They get the defect as reported beside it, not in its place [3].
  - With no product model or named criterion, the request leaves the promise out and only the reported defect counts [3].
- Acceptance criteria:
  - Given a committed fix with no plan, when /review-work runs, then its request opens and gets a verdict [1]
  - Given that fix, then the request's text says what the commits say and names the broken promise [1]
  - Given a fix that leaves the defect in place, when reviewed, then a finding says so [1]
  - Given a broken criterion no test covers, when reviewed, then a must-fix finding says so [3]
  - Must never: a fix is refused for having no plan or task list [1]
  - Must never: a reviewer gets a commit message or the request's text [2]
- Example: the request "The reset link expires after an hour" names the broken promise; reviewers also check "the link never expires".

## Sources
- [1] document: statement-2026-12-25-what-the-reviews-settled.md:23-24
- [2] code: garura:core/components/commands/review-work/SKILL.md:72-86
- [3] document: clarifications-2026-12-25.md:7-12
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344

# Feature: Show the verdict to the person before it is posted

Serves: bi-16   ·   Stage: proposed

## Intent
When the project asks for it, the person reads the verdict on one page before it goes on the pull request; the verdict is posted either way.

## Context
- Who: a developer or a tech lead, when the stop of /review-work is on; it is off by default [1] [2].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: changing the verdict, which no person or command does by hand.

## Expectation
- What the person sees and enters: one page, whole [6]: what they approve, the verdict and why, every finding the comment will post, the worst first [7], what nobody looked at, what changed since last time, every open question in full, and links to the comment and every finding; they type their answer [3] [4].
- When it is refused: never.
- What the product keeps: the person's words as typed, who and when [1].
- What it sends: nothing.
- Rules:
  - A script writes the page from the verdict; a check reads it, and it is shown exactly as it is [1] [3] (proven by [5]).
  - What nobody looked at names a guard that was off, the light depth's single reviewer, and the promised behaviours no test guards [3].
- Acceptance criteria:
  - Given a verdict, when the page is written, then the page check passes it [3] (proven by [5])
  - Given the stop off, when the run goes on, then the verdict is posted with no page [1] (not proven by a test)
  - Given a verdict with six findings, when the page is written, then it names all six [7] (proven by [8])
  - Must never: a page is written by hand [1] (not proven by a test)
  - Must never: the page merges anything [3] (not proven by a test)
- Example: the page says "The reviewers ask for changes: 1 problem must be fixed", lists F1, and the developer types "yes".

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/review-work/SKILL.md:105-110
- [2] code: garura:core/config.yaml:163
- [3] code: garura:core/components/commands/review-work/scripts/review_run.py:132-162
- [4] document: garura:core/components/commands/review-work/reference/ice.md:55
- [5] test: garura:core/components/commands/review-work/scripts/test_review_run.py:108-118
- [6] person: statement-2026-12-28.md:2
- [7] person: statement-2026-12-28.md:11
- [8] test: garura:core/components/commands/review-work/scripts/test_review_run.py:120-132

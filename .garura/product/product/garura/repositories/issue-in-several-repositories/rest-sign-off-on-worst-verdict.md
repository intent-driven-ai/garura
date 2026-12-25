# Feature: Rest the sign-off on the worst verdict

Recommended: R92, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
Who signs off an issue in several repositories sees the worst verdict of them all, and which of them nobody checked [1].

## Context
- Who: a product owner, a tech lead or a developer, who types /learn-work with their sign-off (A10).
- Depends on: A10, A66.
- Read first: the capability's rules; fn-record-sign-off; fn-sign-off-despite-verdict.
- Out of scope: checking a repository (fn-check-each-repository).

## Expectation
- What the person sees and enters: their words; the comment before it is posted, with the worst verdict and each repository nobody checked [1].
- When it is refused:
  - Record the sign-off > verdict not a pass
- What the product keeps: the sign-off, with the verdict it rests on and the repositories nobody checked [1].
- What it sends: one comment on the issue (fn-record-sign-off).
- Rules:
  - A failed verdict is the worst, then one that is incomplete or missing, then a pass (A66).
  - Each repository nobody checked is named [1].
- Acceptance criteria:
  - Given web-app passed and api failed, when the person signs off, then it rests on the fail [1]
  - Given web-app passed and api was never checked, when the person signs off, then the comment names api as not checked, and it is no pass [1] (A66)
  - Given both passed, when the person signs off, then it rests on a pass [1]
  - Must never: the comment gives the better verdict alone [1]
  - Must never: a repository nobody checked is left out of the comment [1]
- Example: web-app passed, and nobody checked api. Priya signs PAY-140 off despite that, and the comment says "incomplete" and names api.

## Sources
- [1] person: statement-2026-12-25.md:13

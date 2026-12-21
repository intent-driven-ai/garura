# Feature: Correct the model at the last page

Serves: bi-1, bi-2   ·   Stage: confirmed - 2026-12-21

## Intent
When the owner corrects or drops something at the last page, their words are applied as a decision to every page they touch, and the page is shown again.

## Context
- Who: a product owner at the keyboard [1].
- Depends on: none.
- Read first: Confirm the model on one page; Apply a change of mind.
- Out of scope: a change of mind brought as a new source.

## Expectation
- What the person sees and enters: what is wrong, or a part to drop and why, in their words [1] [2].
- When it is refused:
  - Correct the model > a part is dropped with no reason
- What the product keeps: a dropped part keeps only its title and one line with the date and the reason; the index marks it dropped [3].
- What it sends: the corrected last page [1].
- Rules:
  - A correction is the owner's decision, applied to every page it touches [2].
  - The last page is shown again without a new review [1].
- Acceptance criteria:
  - Given a part to drop with its reason, when it is dropped, then its page holds its title and the date and the reason [3] (proven by [4])
  - Given a correction, when a new author has applied it, then the last page is shown again [1] (not proven by a test)
  - Must never: a part is dropped with no reason [5] (proven by [4])
  - Must never: a new review runs after a correction [1] (not proven by a test)
- Example: the owner types "drop the waiting list, nobody asked for it"; its page becomes one line saying so, and the page is shown again.

## Sources
- Checked against: garura 025280d38acb23c0ac5fc551b6cdb2e9e61ebd1e
- [1] code: garura:core/components/commands/specify-product/SKILL.md:108-110
- [2] code: garura:core/components/agents/product-manager.md:68-71
- [3] code: garura:core/components/commands/specify-product/scripts/set_stage.py:85-91
- [4] test: garura:core/components/commands/specify-product/scripts/test_set_stage.py:75-81
- [5] code: garura:core/components/commands/specify-product/scripts/set_stage.py:65-66

# Feature: Apply a change of mind

Serves: bi-38   ·   Stage: confirmed - 2026-12-21

## Intent
When the owner states a decision that replaces a rule, every page it touches says the new rule, and what it replaced shrinks to a stub.

## Context
- Who: a product owner at the keyboard [1].
- Depends on: none.
- Read first: bi-2; Write the model from a brief.
- Out of scope: a correction at the last page, which Correct the model at the last page covers.

## Expectation
- What the person sees and enters: the change in their own words, for a model that is there [2].
- When it is refused:
  - Change the model > the check still fails after its one round of fixes
- What the product keeps: the new source beside the old ones; each replaced part marked superseded, with what replaced it and the two to four words of the old rule; the decision under the README's Decisions [3].
- What it sends: nothing until the last page.
- Rules:
  - A decision the owner states is applied, not asked [2] [3].
  - A question is raised only when the decision leaves something unclear, with a proposed answer [3].
- Acceptance criteria:
  - Given a replaced part, when the check runs, then it must name what replaced it and its page must be a stub of a title and at most five lines [4] (proven by [5])
  - Given the old rule's words still on a live page, when the check runs, then it fails [4] (proven by [6])
  - Given the old rule named under the README's Decisions, when the check runs, then it passes [4] (proven by [7])
  - Must never: a live feature serves only a replaced intent [4] (proven by [8])
  - Must never: a replaced assumption is cited as if it still stands [4] (proven by [9])
- Example: "we've decided: no late-cancellation fee"; the fee's feature becomes a stub, and no page still charges it.

## Sources
- Checked against: garura 025280d38acb23c0ac5fc551b6cdb2e9e61ebd1e
- [1] document: garura:core/components/commands/specify-product/reference/ice.md:26
- [2] code: garura:core/components/agents/product-manager.md:50
- [3] code: garura:core/components/skills/author-product-spec/SKILL.md:199-218
- [4] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:24-29
- [5] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:270-288
- [6] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:290-294
- [7] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:304-307
- [8] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:309-314
- [9] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:296-302

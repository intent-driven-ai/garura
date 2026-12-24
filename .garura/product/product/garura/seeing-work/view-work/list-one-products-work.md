# Feature: List the open work of one product

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
In a repository of several products, the person names one and sees only the open issues kept for it, and the view of one issue names the product it is on.

## Context
- Who: anyone on the team who types /view-work with a product's name [1].
- Depends on: none.
- Read first: List every open issue with a branch or a plan.
- Out of scope: the issues of the other products.

## Expectation
- What the person sees and enters: a product's name, as /view-work argus; the same table as the view of all open work; the view of one issue shows "Product: <name>" under its title [1] [2].
- When it is refused:
  - See one product's open work > nothing open for it
- What the product keeps: nothing; it reads the product remembered for each issue, as DATA.md names it [3].
- What it sends: nothing.
- Rules:
  - An issue is listed only when the product remembered for it is the one named [4] [3] (proven by [5]).
  - An issue with no product remembered is in no product's list [3].
- Acceptance criteria:
  - Given #42 kept for argus and #43 for garura, when the person types /view-work argus, then only #42 is listed [4] (proven by [5])
  - Given #43 kept for garura, when the person types /view-work #43, then the view shows "Product: garura" [2] (proven by [5])
  - Given no open issue kept for shop, when the person types /view-work shop, then the sentence of nothing open for it shows [6] (proven by [5])
  - Must never: an issue of another product is listed [4] (proven by [5])
  - Must never: an issue with no product remembered is listed under a product [3] (not proven by a test)
- Example: Ravi types /view-work argus; #42 is listed, and #43, kept for garura, is not.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/view-work/SKILL.md:19
- [2] code: garura:core/components/commands/view-work/scripts/view.py:436
- [3] code: garura:core/components/commands/_shared/places.py:143-152
- [4] code: garura:core/components/commands/view-work/scripts/view.py:404-405
- [5] test: garura:core/components/commands/view-work/scripts/test_view.py:419-434
- [6] code: garura:core/components/commands/view-work/scripts/view.py:410-413

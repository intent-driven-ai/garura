# Feature: Show that every commit was reviewed when a plan's branch lands

Recommended: R24, from a document

Serves: bi-18, bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
When a plan's branch lands, the person sees before the merge that every commit on it was reviewed and that the plan, its items and the commits agree [1] [2].

## Context
- Who: a developer or a tech lead, who says yes to the merge [2].
- Depends on: none.
- Read first: bi-18; bi-16; Approve the merge on one page.
- Out of scope: the merge and its yes; reviewing the skipped commits; changing a plan's items [6].

## Expectation
- What the person sees and enters: the evidence of the landing, before the merge [2] [3].
- When it is refused:
  - Merge > not ready
- What the product keeps: the evidence of a plan's landing, as DATA.md names it [3].
- What it sends: nothing of its own.
- Rules:
  - Every commit that reaches the base was reviewed once; a skipped commit is reviewed in the landing [2] [4].
  - What a pull request already reviewed is not reviewed again [4].
  - Open items never hold the plan back; each is named [2] [4].
  - A disagreement between the plan, its items and the commits stops the landing until it is fixed [4].
  - The test and lint run made after the base was brought in is cited, not run again [2].
- Acceptance criteria:
  - Given every commit came in through a reviewed pull request, when the branch lands, then each is listed with it and none is reviewed again [5]
  - Given one commit no pull request reviewed, when the branch lands, then it is listed as skipped and reviewed before the merge [5]
  - Given an item marked Done whose issue is open, when the branch lands, then the landing names it and nothing is merged [5]
  - Must never: a commit no review read reaches the base [4]
  - Must never: the landing merges while the plan, its items and the commits disagree [4]
- Example: a bank's plan pauses with nine stories done and two open; the nine are listed with their pull requests, the two as open.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/capability.md:18
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:4-10
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:24-25
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:28-31
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:35-37
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:40-42

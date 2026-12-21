# Feature: Send a finding that keeps coming back to a person

Recommended: R22, from a document

Serves: bi-16, bi-15   ·   Stage: confirmed - 2026-12-21

## Intent
When the same finding comes back after the review rounds the project allows, a person decides it, rather than another round going to the developer [1] [2].

## Context
- Who: the product owner, or the person they name [2].
- Depends on: Send each finding to whoever can fix it.
- Read first: bi-16; Check the whole work again as the product changes.
- Out of scope: what the person decides.

## Expectation
- What the person sees and enters: the finding, with each round's verdicts [2].
- When it is refused: never.
- What the product keeps: the rounds of each finding, and each round's verdict [2] [3].
- What it sends: the finding and each round's verdicts, to the person [2].
- Rules:
  - A round is one change to the code and one run of the review or the check [2].
  - How many rounds come before a person decides is a project setting [4].
  - Today nothing counts rounds, or sends a finding that keeps coming back to a person [5].
- Acceptance criteria:
  - Given the same finding back after the rounds the project allows, when the verdict is given, then the finding goes to a person with each round's verdicts [1] [2]
  - Given a finding back before the rounds are used up, when the verdict is given, then it goes back to whoever can fix it [4]
  - Must never: a finding goes round again to the developer once the rounds are used up [4]
  - Must never: the number of rounds is fixed by the product rather than set by the project [4]
- Example: a shop allows two rounds; a missing check of the card's expiry comes back a third time, and the owner sees all three verdicts.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:20
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:12
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:35
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:36-37
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:18

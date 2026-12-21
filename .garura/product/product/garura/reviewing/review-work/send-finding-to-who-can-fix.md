# Feature: Send each finding to whoever can fix it

Recommended: R20, from a document

Serves: bi-15, bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
Each finding goes back to the one who can fix it, as what is wrong, where and the way back, never as the check itself [1] [2].

## Context
- Who: the developer, the test writer, or a person who must decide; nobody types anything [1].
- Depends on: none.
- Read first: bi-15; Decide the verdict by rule.
- Out of scope: fixing the finding (/fix-work); merging.

## Expectation
- What the person sees and enters: a finding a person must decide: what is wrong, where, what it leads to and its label [3].
- When it is refused: never.
- What the product keeps: for each finding, where it went, in the verdict [4].
- What it sends: each finding, to the one who can fix it [1].
- Rules:
  - A finding for the builder names what is wrong, where by file and line, and what must be true again; never the check, its rule, its id or its tool [2].
  - A finding about a test never goes to the builder, who never sees a test [5].
  - A finding that needs judgment the builder does not hold, or one in doubt, goes to a person [5] [6].
  - Today the findings are posted on the pull request as one comment, and nothing sends them by who can fix them [7].
- Acceptance criteria:
  - Given a finding the builder can fix alone, when it is sent, then it goes to the developer with what is wrong, where and the way back [1] [2]
  - Given a finding about a test, when it is sent, then it goes to the test writer [1]
  - Given a finding that needs a person's judgment, when it is sent, then it goes to a person [1] [5]
  - Must never: a finding about a test goes to the builder [5]
  - Must never: a finding names the check, its rule, its id or its tool to the builder [2]
- Example: in a clinic's booking app, a failed save is dropped and a test asserts nothing; the developer gets the first, the test writer the second.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:9
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:12
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:11
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:39
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:16-20
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:22
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:29

# Feature: Send each failure back as a symptom and a way back

Recommended: R28, from a document

Serves: bi-21, bi-10   ·   Stage: confirmed - 2026-12-21

## Intent
Each failure goes back as a symptom and a way back, never as the failing check, to the builder when the builder can fix it alone and to a person when a person must decide [1] [2].

## Context
- Who: the product, a script; a developer or the product owner reads it [2].
- Depends on: none.
- Read first: bi-21; Name each failure and point it to /fix-work.
- Out of scope: writing the eval and its ways back; the fix; running the checks [5].

## Expectation
- What the person sees and enters: what the product does wrong and the way back, in plain words; in the verdict, where each went [2] [3].
- When it is refused: never.
- What the product keeps: the way back of a QA failure, as DATA.md names it [3].
- What it sends: each way back, to the developer or to the product owner [2] [4].
- Rules:
  - Only the way back kept beside the eval is read, never the line it guards [2] [4].
  - The way back is guidance, never code, and it decides who gets it [4].
  - A failed criterion with no way back sends its own line, with what the product did instead [2] [4].
  - After the work was accepted, a failure goes to the defect fix [2] [4].
  - Today each failure points to /fix-work by its criterion id [7].
- Acceptance criteria:
  - Given a failure the builder can fix alone, when it is sent back, then the developer gets the symptom and the way back [6]
  - Given a failure a person must decide, when it is sent back, then it goes to the product owner, not the developer [6]
  - Must never: what goes back names the check, the scenario or the line it guards [2] [4]
- Example: "Two patients can book the same 10:00 slot when they book at the same time. Make the second one see that the slot is gone." [2]

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/capability.md:9
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:4-10
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:24-25
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:28-35
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:49-53
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:41-46
- [7] code: garura:core/components/commands/validate-work/scripts/verdict.py:177-180

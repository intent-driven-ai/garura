# Feature: Walk the work with a keyboard alone and with a screen reader

Recommended: R32, from a document

Serves: bi-22   ·   Stage: confirmed - 2026-12-21

## Intent
What a tool cannot check, a person who is not the builder checks by walking the work end to end with a keyboard alone and with a screen reader [1] [2].

## Context
- Who: a person who is not the builder, named by the product owner [2] [3].
- Depends on: none.
- Read first: bi-22; Check accessibility against WCAG 2.2 AA.
- Out of scope: running the tools; the verdict; user acceptance testing [5].

## Expectation
- What the person sees and enters: for each step, a pass or a fail, the way it was walked and what they found [2].
- When it is refused:
  - Plan the lenses > no screen
- What the product keeps: a walk by a person, as DATA.md names it [2].
- What it sends: nothing of its own.
- Rules:
  - What is checked comes from the quality bar and the surface's guideline; a tool's clean run never stands in for it [2] [3].
  - The walk runs in the testing environment, and is recorded so a second person can walk the same steps [2] [3].
  - With no person named, every part goes to the product owner [2].
- Acceptance criteria:
  - Given a step where the keyboard cannot leave a field, when the walk ends, then that part fails and the step is named [4]
  - Given no person named to walk, when the run ends, then each part is "not walked", not passed [4]
  - Must never: the builder walks its own work, or the walk's record reaches the builder [3]
- Example: a patient who cannot see the screen books a clinic visit with a screen reader alone [2].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/capability.md:7
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/fn-walk-with-keyboard-and-screen-reader/feature.md:4-14
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/fn-walk-with-keyboard-and-screen-reader/feature.md:33-40
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/fn-walk-with-keyboard-and-screen-reader/feature.md:46-51
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/fn-walk-with-keyboard-and-screen-reader/feature.md:54-57

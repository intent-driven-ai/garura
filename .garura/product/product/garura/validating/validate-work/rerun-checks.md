# Feature: Run the checks again as the product changes

Recommended: R29, from a document

Serves: bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
When the built product changes, the whole eval runs again after a fix, with the checks that passed before, and each one that passed before and fails now is named [1] [2].

## Context
- Who: the product; a developer or a tech lead reads the new verdict [2].
- Depends on: none.
- Read first: bi-21; Send each failure back as a symptom and a way back.
- Out of scope: the fix; when each run starts; adding scenarios [5].

## Expectation
- What the person sees and enters: a new verdict for each run [2] [3].
- When it is refused: never.
- What the product keeps: the verdicts of earlier QA runs, as DATA.md names it [2] [3].
- What it sends: after the rounds the project allows, the next way back to a person, with each round's verdicts [2] [3].
- Rules:
  - Every scenario runs, every time, on the eval as it is now [2] [3].
  - Each verdict is kept beside the earlier ones, never written over [3].
  - The number of rounds is a project setting [3].
- Acceptance criteria:
  - Given a fix made from a way back, when the eval runs again, then every scenario runs and a new verdict is kept beside the first [4]
  - Given new work on a product whose other work passed, when the checks run again, then a scenario that passed before and fails now is named [4]
  - Given the same failure after the rounds allowed, when the eval runs again, then the next way back goes to a person [4]
  - Must never: a run changes, skips or leaves out a scenario to reach a pass [3]
- Example: a shop fixes its checkout; a basket scenario that passed last week now fails and is named.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/capability.md:10
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-rerun-evals/feature.md:4-12
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-rerun-evals/feature.md:30-35
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-rerun-evals/feature.md:41-44
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-rerun-evals/feature.md:47-50

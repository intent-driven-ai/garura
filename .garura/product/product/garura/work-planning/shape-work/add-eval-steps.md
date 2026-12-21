# Feature: Add a step library for a kind of surface

Recommended: R10, from a document

Serves: bi-10   ·   Stage: confirmed - 2026-12-21

## Intent
A kind of surface with no step library yet, such as a browser page or a mobile app, gets one through a context update a person approves, so its features get an eval.

## Context
- Who: the eval engineer proposes the steps; a person approves them [1] [2].
- Depends on: none.
- Read first: bi-10; Write the hidden eval of each planned feature.
- Out of scope: writing the scenarios; running the steps.

## Expectation
- What the person sees and enters: a context update holding the new library, or new sentences for one that exists; they approve or reject it [1] [2].
- When it is refused: never.
- What the product keeps: the step library of a kind of surface, once approved [1] [2].
- What it sends: nothing.
- Rules:
  - A step library is the fixed list of sentences an eval step may use on one kind of surface [2].
  - Each sentence is one exact action or check and says what a runner does for it; what only the build makes is a name in square brackets [3].
  - Steps come from the project's context and code first, then wider context; research counts only after a person approves it [2].
  - No eval uses a sentence before a person approves it [2].
  - Today such a feature is written as Untestable, with a question asking for a library [4].
- Acceptance criteria:
  - Given a feature on a browser page and no browser library, when the library is added, then a context update holds its sentences, each with what a runner does [1] [3]
  - Given an approved library, when the eval of a feature on that surface is written, then its scenarios use the library's sentences [2]
  - Must never: an eval uses a sentence no person approved [2]
  - Must never: a sentence leaves the runner a choice [3]
- Example: the clinic's booking page is the first browser surface; a person approves a browser library, and the booking eval stops being Untestable.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/write-work-evals/capability.md:14
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/write-work-evals/fn-add-eval-steps/feature.md:5-9
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/write-work-evals/fn-add-eval-steps/feature.md:23-25
- [4] code: garura:core/components/skills/author-hidden-eval/SKILL.md:44-46

# Feature: Move a part to another model on the record of its runs

Recommended: R64, from a document

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
When the record of runs shows a part is slow or costly for a simple job, or falls short on a hard one, a person moves it to a cheaper or a stronger model, and an eval checks the part on its new model before the move lands [1].

## Context
- Who: a team lead, who reads the record of runs and edits the project's settings of Garura (A9) [1].
- Depends on: A9.
- Read first: bi-34; fn-change-model-of-any-part; R60.
- Out of scope: recording each step's model, time and cost (C19, R60); choosing at run time (fn-choose-model-when-run).

## Expectation
- What the person sees and enters: the part, the new model [1].
- When it is refused: never.
- What the product keeps: the eval's result; the new model only when the eval passes [1].
- What it sends: the eval's result, to the person who asked for the move.
- Rules:
  - The person decides the move; the record of runs is what they decide from [1].
  - A move whose eval fails does not land, and the person is told [1].
  - Today each run keeps the model, time and cost of each start of an agent (fn-keep-what-run-used) [2].
- Acceptance criteria:
  - Given the record shows a part costly for a simple job, when the person moves it to a cheaper model and the eval passes, then the part runs on that model [1]
  - Given the eval fails on the new model, when the move is asked, then the part stays on its model [1]
  - Must never: a move lands before its eval passes [1]
  - Must never: a part is moved with no person asking [1]
- Example: a bank's team sees the plan writer cost the most of every run for small changes; it moves it to a cheaper model, the eval passes, and the next runs cost less.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:34
- [2] code: garura:core/components/commands/_shared/usage.py:1-27

# Feature: Choose each step's model and effort by its job when it runs

Recommended: R65, from a document

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
When a step runs, its model and effort are chosen by what it must do, once the records of runs show this pays [1].

## Context
- Who: the product, when it starts a step [1].
- Depends on: none.
- Read first: bi-34; fn-move-part-model-on-record.
- Out of scope: a model the team set (fn-set-model-per-job); moving a part by hand (fn-move-part-model-on-record).

## Expectation
- What the person sees and enters: nothing.
- When it is refused: never.
- What the product keeps: for each step, the model and effort chosen [1].
- What it sends: nothing.
- Rules:
  - It is used only once the records of runs show it pays [1].
  - Today each step's model is the one the settings name, and its effort the one its file or the depth names (fn-set-model-per-job, fn-give-agent-effort) [2].
- Acceptance criteria:
  - Given the records show it pays, when a step runs, then its model and effort are chosen by what it must do [1]
  - Given the records do not show it pays, when a step runs, then it runs on the model the settings name [1] [2]
  - Must never: a step's model is chosen at run time before the records show it pays [1]
  - Must never: a step runs with no model or no effort [1]
- Example: a school's team runs many small fixes; once the records show it pays, a one-line fix's analysis runs on a cheaper model, and a fix across many files on a stronger one.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:35
- [2] code: garura:core/config.yaml:131-154

# Feature: Change the model of any part in the settings

Recommended: R63, from a document

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A team changes the model of any part, each skill and each agent, in its settings, and each part's maker names its default model and effort by one written rule, so each part runs on the right model [1] [2].

## Context
- Who: a team lead, who edits the project's settings of Garura (A9); the maker of a part, who names its default [1].
- Depends on: A9.
- Read first: bi-34; fn-set-model-per-job; fn-give-agent-effort.
- Out of scope: moving a part on the record of its runs (fn-move-part-model-on-record); choosing at run time (fn-choose-model-when-run).

## Expectation
- What the person sees and enters: a model for any skill or agent, by its name [1].
- When it is refused: never.
- What the product keeps: each part's model the team set, in the project's settings of Garura; each part's default model and effort in the part itself [1].
- What it sends: nothing.
- Rules:
  - One written rule gives the model and effort of each kind of part [1] [3].
  - A model the team sets wins over the part's default [1].
  - Today the settings name a model for each step of each role that thinks and for the test writer, the builder and the reviewers only (Q23) [4].
- Acceptance criteria:
  - Given a team sets a skill's model, when the skill runs, then it runs on that model [1]
  - Given a part with no model set by the team, when it runs, then it runs on the model and effort its maker named [1]
  - Must never: a part names no model or no effort [1] [3]
  - Must never: a model the team set is passed over for the part's default [1]
- Example: a clinic's team sets the skill that writes the task plan to a cheaper model; every other part keeps its default.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:31
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:29
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:38
- [4] code: garura:core/config.yaml:131-154

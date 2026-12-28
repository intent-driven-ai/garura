# Feature: Keep the work items in step with the model

Recommended: R9, from a document

Serves: bi-41   ·   Stage: confirmed - 2026-12-21

## Intent
When the intent or the product model changes while work goes on, the work items change with it, and a feature found during the work joins the model and its work item, on one approval, so nobody builds what the model no longer asks.

## Context
- Who: the tech lead or developer, who approves the changes once [1] [2].
- Depends on: none.
- Read first: bi-9; Cut the work into vertical slices, one story per feature.
- Out of scope: running the work items, their order and their status [3].

## Expectation
- What the person sees and enters: the changes proposed to the work items in one working session, and any feature found during the work; they approve once, or say what to change [1] [2].
- When it is refused: never.
- What the product keeps: the work items, changed; a found feature in the model, its slice and its epic [1] [2].
- What it sends: the changed work items to the tracker, after the approval [1].
- Rules:
  - The intent and the model change while work goes on, so the work items follow them [4].
  - Epics, stories, chores, bugs and spikes are added, moved, renamed and rewritten in one working session, on one approval [1].
  - A feature found while the work goes on goes into the product model, its slice and its epic, on one approval [2].
  - It was built once and dropped with the plan plays [5].
- Acceptance criteria:
  - Given a feature page that changed while its story is open, when the work items are brought in step, then the story is rewritten from the new page on one approval [1] [4]
  - Given a feature found during the work, when it is approved, then it is in the model, its slice and its epic [2]
  - Must never: a work item changes without the person's approval [1]
  - Must never: a found feature gets a work item but no page in the model [2]
- Example: during the clinic's booking work the team finds that patients need to move a visit; on one approval, moving a visit joins the model and gets its story under the booking epic.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:16
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:17
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:40
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:38
- [5] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:65

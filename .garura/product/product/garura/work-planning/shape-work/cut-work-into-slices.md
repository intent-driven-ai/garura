# Feature: Cut the work into vertical slices, one story per feature

Recommended: R8, from a document

Serves: bi-41   ·   Stage: confirmed - 2026-12-21

## Intent
The work is cut into an epic in the tracker for each vertical slice, with a story under it for each feature, so each feature is the one issue it becomes and each piece is a path a person can test end to end.

## Context
- Who: the tech lead or developer, who says yes to the cut [1] [5].
- Depends on: none.
- Read first: bi-9; Find or open the work's one issue.
- Out of scope: running the work items, their order and their status [3]; a chore, a bug or a spike under a story.

## Expectation
- What the person sees and enters: the epics and stories proposed for the features they want worked on; they say yes, or what to change [1] [5].
- When it is refused: never.
- What the product keeps: a work item for each slice and one for each of its features [1].
- What it sends: the epics and stories to the tracker, after the yes [5].
- Rules:
  - The work is always split along a vertical slice: an ordered group of features, from any capabilities, that one person can test end to end on one screen or surface [1] [4].
  - Each story is the one issue its feature becomes (C4) [7].
  - An epic's title says what a person can see the product do [1].
  - A story is written from the intent, context and expectation of its feature and of its capability [2].
  - It was built once and dropped with the plan plays [6].
- Acceptance criteria:
  - Given features that form two slices, when the work is cut, then two epics are made, each with one story for each of its features [1]
  - Given a feature, when its story is written, then it rests on its feature's and its capability's intent, context and expectation [2]
  - Must never: a split cuts across a slice, so a piece cannot be tested end to end [4]
  - Must never: an epic or a story is made before the person's yes [5]
- Example: a clinic's booking and its text reminder are two slices; booking's epic holds a story for choosing a time and one for confirming.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:9
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:10
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:40
- [4] document: answers-c4-2026-12-16.md:2
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:14
- [6] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:93
- [7] document: answers-c4-2026-12-16.md:1

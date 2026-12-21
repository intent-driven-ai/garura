# Feature: Show one plan as a tree

Recommended: R35, from a document

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
A person sees one plan's open work as a tree, with its done and dropped work hidden and counted, so they know where the plan stands without reading every issue [1] [2].

## Context
- Who: anyone on the team, who reads where a plan stands [3].
- Depends on: none.
- Read first: bi-25; Set the status of each item and of its plan in one approved session. A plan here is the work toward one business intent, a tree of its work items [4].
- Out of scope: changing a status; reading the tracker [5].

## Expectation
- What the person sees and enters: the plan's name; then its open items as a tree with each item's status, a count of the Done and Dropped items hidden, and after it each plan it needs [1].
- When it is refused: never.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - The plan file, and git for the branch, are the one source; the tracker is not read and no model is called [5] [6].
  - The same files print the same view every time [6].
  - Today no command does this: the play that did, /show-plan, was removed [7].
- Acceptance criteria:
  - Given a plan with two open items and three Done, when it is shown, then the two open items show as a tree and the three Done are hidden and counted [1]
  - Given a plan that needs another plan, when it is shown, then the needed plan prints after it [1]
  - Must never: the view reads the tracker or calls a model [5]
  - Must never: showing the plan changes a status, the plan file or the tracker [5] [8]
- Example: The clinic's booking plan has the sign-in story In Progress, the reminder story Not Started and three stories Done; the tree shows the two open stories and "3 hidden", then the payments plan it needs.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:36
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:62
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:56
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:8
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:81
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:87
- [7] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:66
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:79

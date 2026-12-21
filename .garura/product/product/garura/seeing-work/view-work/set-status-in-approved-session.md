# Feature: Set the status of each item and of its plan in one approved session

Recommended: R34, from a document

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
A person sets each item's status and the plan's Status and Direction as the work runs, and nothing lands before a plain "approved" [1] [2].

## Context
- Who: the product owner [3].
- Depends on: none.
- Read first: bi-25. A plan here is the plan of a business intent, as DATA.md names it, not an issue's plan of tasks [4].
- Out of scope: making or changing the work items; cutting or landing a plan's branch [6].

## Expectation
- What the person sees and enters: in their own words, each item's status and the plan's Status and Direction, from the values DATA.md names; then the list of what will land, and their "approved" [1] [2].
- When it is refused: never.
- What the product keeps: the statuses and the Direction, in one change on the plan's own branch [2] [8].
- What it sends: the statuses to the tracker and the plan file, on "approved" [2].
- Rules:
  - A person sets every status and the direction; nothing rolls up [1] [5].
  - An item whose own issue closed is put on the list, and lands only on the person's "approved" [9].
  - What lands is exactly the list the person saw [10].
  - A rule break is shown with what works instead; the person may land it anyway, the override recorded [7].
  - Today no command does this; /update-plan was removed [11].
- Acceptance criteria:
  - Given one item set to Now and the Direction set to next, when the person says "approved", then both land in the tracker and the plan file in one change [2]
  - Given an item whose own issue closed, when a session opens, then it is on the list as Done [9]
  - Must never: anything lands before a plain "approved" [10]
  - Must never: more or less lands than the list the person saw [10]
- Example: The product owner sets a clinic's sign-in story to Now and its plan's Direction to next; on "approved" both land in one change.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:9
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:37
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:56
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:8
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:79
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:73-74
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:92
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:91
- [9] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:25
- [10] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:82
- [11] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:65

# Feature: Let a plan item's status follow its own issue

Recommended: R68, from a document

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
When a work item's own issue closes, its item in the plan reads Done or Dropped, and no status is worked out from the items under it [1].

## Context
- Who: the product, for a person who reads where the work stands in the plan (A10) [1].
- Depends on: A10.
- Read first: bi-35; DATA.md, The plan of a business intent.
- Out of scope: the statuses a person sets in a plan session (C11).

## Expectation
- What the person sees and enters: nothing; the item's status changes when its issue closes [1].
- When it is refused: never.
- What the product keeps: the item's status in the plan (DATA.md, The plan of a business intent) [1].
- What it sends: nothing.
- Rules:
  - An issue closed as done makes its item Done; one closed as not planned makes it Dropped [1].
  - An item above is never closed because every item under it closed [2].
  - Garura did this once and dropped it [3].
- Acceptance criteria:
  - Given an item whose issue closes as done, when the plan is read, then the item is Done [1]
  - Given an item whose issue closes as not planned, when the plan is read, then the item is Dropped [1]
  - Must never: an item is set Done because the items under it are done [1] [2]
  - Must never: an item's status changes while its own issue is open [1]
- Example: the story "Book a visit" closes as done; its item reads Done, and its epic stays In Progress.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:29
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:44
- [3] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:65-66
- [4] person: statement-2026-12-21-c21-recs.md:1

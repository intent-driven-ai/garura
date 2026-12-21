# Feature: Scan every push for client, company and personal references

Recommended: R26, from a document

Serves: bi-20   ·   Stage: confirmed - 2026-12-21

## Intent
Every push is scanned first for client, company and personal references, and one found stops the push with nothing pushed [1] [2].

## Context
- Who: the product, before each push it makes; a developer reads the message [2].
- Depends on: none.
- Read first: bi-20; Stop on a file that looks like a secret.
- Out of scope: keeping a secret out of a commit; the review [6].

## Expectation
- What the person sees and enters: nothing when the push is clean; when a reference is found, a message that names each file and line [3].
- When it is refused: never.
- What the product keeps: the list of protected names, kept outside the repository, as DATA.md names it [2] [4].
- What it sends: the push, only when nothing is found [3].
- Rules:
  - Every push the product makes is scanned first, its records too [2] [4].
  - It looks for a protected name, a person's own email or user name, and a home-folder path [2].
  - A found reference stops the push; it is never only a warning [4].
  - Paths in the product's records are relative to the repository's root [2] [4].
  - Today only a secret is looked for before a commit [7].
- Acceptance criteria:
  - Given a commit that adds a protected name to a review record, when it is pushed, then the push stops and nothing reaches the code host [5]
  - Given a run record that holds a home-folder path, when it is pushed, then the push stops and the message names the file and the line [5]
  - Given a clean change, when it is pushed, then the scan passes and the push goes through [5]
  - Must never: a push carries a protected name, a personal reference or a home-folder path [1] [4]
  - Must never: the list of protected names is kept in a file in the repository [4]
- Example: a consultancy's review record names the client; its push stops.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/capability.md:20
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:4-15
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:28-29
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:32-35
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:39-41
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:44-46
- [7] code: garura:core/components/commands/_shared/secret_check.py:2-20

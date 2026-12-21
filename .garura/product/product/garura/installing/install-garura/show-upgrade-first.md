# Feature: Show what an upgrade changes and wait for a yes

Recommended: R40, from a document

Serves: bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
Before an upgrade changes anything, it shows the two versions, the notes of each release between them and what changes in this project, and it moves the project only on the person's yes [1].

## Context
- Who: the person who upgrades [1].
- Depends on: Cut each release with notes on what it changes.
- Read first: the capability's rules; Install through one engine from either way in.
- Out of scope: how each release's notes are written, which cutting the release does.

## Expectation
- What the person sees and enters: the version before and after, the notes of each release between them, the list of what changes in this project; then their yes or no [1].
- When it is refused:
  - Upgrade > the version does not exist
- What the product keeps: on a yes, the new version on the install record [1].
- What it sends: nothing.
- Rules:
  - Nothing in the project changes before the person's yes [1].
  - On a yes the upgrade moves the project, records the new version and reports what changed [1].
- Acceptance criteria:
  - Given a project two releases behind, when an upgrade starts, then the person sees both versions and the notes of both releases before anything changes [1]
  - Given the person says no, when the upgrade ends, then the project is as it was [1]
  - Given the person says yes, when the upgrade ends, then the record holds the new version and the person sees what changed [1]
  - Must never: an upgrade changes a file before the person's yes [1]
- Example: Ravi upgrades the shop's project; he reads the notes of the two releases since his version and the list of parts that change, says yes, and the record shows the new version.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/upgrade-project/capability.md:26

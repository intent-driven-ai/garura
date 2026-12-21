# Feature: Follow a renamed part in the settings

Recommended: R46, from a document

Serves: bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
On an upgrade, a setting that names a part the new version renamed follows its new name, so the setting keeps working [1].

## Context
- Who: the product, for the person who upgrades [1].
- Depends on: none.
- Read first: the capability's rules; Keep the person's settings and add only what they lack.
- Out of scope: any other value of the settings, which stays as the person set it.

## Expectation
- What the person sees and enters: each setting that now names the new part [1].
- When it is refused: none.
- What the product keeps: the settings, with the new name [1].
- What it sends: nothing.
- Rules:
  - Only the name of a renamed part changes in a setting; every value the team set stays [1].
- Acceptance criteria:
  - Given a setting that names a part the new version renamed, when the project is upgraded, then the setting names the new part [1]
  - Must never: a setting keeps naming a part that is gone under its old name [1]
  - Must never: a value the team set changes for any reason other than a rename [1]
- Example: the team's settings name a command the new version renamed; after the upgrade they name the new command, and the rest is as it was.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/upgrade-project/capability.md:30

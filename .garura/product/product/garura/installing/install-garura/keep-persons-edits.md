# Feature: Keep a person's edits to an installed part

Recommended: R42, from a document

Serves: bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
An upgrade finds each installed part a person changed since it was laid, shows the change, and asks before it replaces the part, so nothing the team's people changed is lost [1].

## Context
- Who: the product, for the person who upgrades [1].
- Depends on: none.
- Read first: the capability's rules; Keep the person's own instructions, agents and skills beside Garura's.
- Out of scope: the person's own parts, which Garura never laid.

## Expectation
- What the person sees and enters: each part they changed, with the change; then their yes or no for each [1].
- When it is refused: none.
- What the product keeps: on a no, the person's changed part as it is [1].
- What it sends: nothing.
- Rules:
  - A part is changed when it differs from what the install laid [1].
  - A changed part is replaced only on the person's yes [1].
- Acceptance criteria:
  - Given an installed part a person changed, when the project is upgraded, then the person sees the change and is asked before the part is replaced [1]
  - Given the person says no, when the upgrade ends, then their changed part is as they left it [1]
  - Must never: a changed part is replaced with no yes [1]
- Example: Ravi added a line to an installed skill; the upgrade shows his line and asks, and he keeps it.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/upgrade-project/capability.md:29

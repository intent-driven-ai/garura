# Feature: Move the product model to the new version's shape on a yes

Recommended: R43, from a document

Serves: bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
An upgrade shows each key, file name, folder and heading of the product model that the new version reads differently, and on the person's yes moves them, never what they say [1].

## Context
- Who: the product, for the person who upgrades [1].
- Depends on: none.
- Read first: the capability's rules; Move earlier work into Garura's folder, never changing it.
- Out of scope: what the model says about the product, which only its author changes.

## Expectation
- What the person sees and enters: each key, file name, folder and heading that moves, from and to; then their yes or no [1].
- When it is refused: none.
- What the product keeps: on a yes, the model in the new version's shape [1].
- What it sends: nothing.
- Rules:
  - Only the model's shape moves: its keys, file names, folders and headings [1].
  - Nothing moves before the person's yes [1].
- Acceptance criteria:
  - Given a model in the old shape, when the project is upgraded, then the person sees each part that moves before anything moves [1]
  - Given the person says yes, when the upgrade ends, then the model has the new shape and every page says what it said before [1]
  - Must never: the upgrade changes what the model says [1]
- Example: the new version reads a heading under a new name; the upgrade shows the heading on every page it moves, Priya says yes, and each page keeps its words.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/upgrade-project/capability.md:31

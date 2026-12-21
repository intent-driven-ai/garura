# Feature: Cut each release with notes on what it changes

Recommended: R41, from a document

Serves: bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
Garura's owner cuts each release as a fixed, named version from Garura's newest work, with notes in plain words on what it changes, so an upgrade has a version to move to and a team can read what it changes [1].

## Context
- Who: Garura's owner [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: moving a project to the release, which the upgrade does.

## Expectation
- What the person sees and enters: the release's name and its notes [1].
- When it is refused: none.
- What the product keeps: the release, fixed, with its notes [1].
- What it sends: the release and its notes, published for the teams that install it [1].
- Rules:
  - A release is fixed: what it holds never changes after it is cut [1].
  - Its notes say in plain words what the release changes [1].
- Acceptance criteria:
  - Given new work since the last release, when the owner cuts a release, then it has a new name and notes on what it changes [1]
  - Given a cut release, when a team upgrades to it, then it gets what the release held when it was cut [1]
  - Must never: a release is cut with no notes [1]
- Example: the owner cuts the next release; its notes say which commands changed and what a team does differently.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/upgrade-project/capability.md:27

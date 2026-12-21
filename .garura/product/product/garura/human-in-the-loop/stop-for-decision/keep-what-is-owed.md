# Feature: Keep what each way past a stop leaves owed, as one list

Recommended: R57, from a document

Serves: bi-32   ·   Stage: confirmed - 2026-12-21

## Intent
Each stop names its way past, and what using it leaves owed is kept with the work and read back as one list, so nothing skipped is lost [1] [2].

## Context
- Who: a person who goes on past a stop; a later command or person who pays what is owed [3].
- Depends on: A7.
- Read first: bi-32; fn-record-every-skipped-stop.
- Out of scope: turning a stop off (fn-set-command-stop); the yeses no setting turns off (fn-list-yeses-always-asked).

## Expectation
- What the person sees and enters: at each stop, its way past and what using it records; on request, one list of what is owed [1].
- When it is refused: never.
- What the product keeps: one entry for each use of a way past, in the issue's own folder, with what was skipped, the stop, who, when, the issue, the branch and what is still to be done [1].
- What it sends: nothing.
- Rules:
  - The way past is offered, never hidden [4].
  - No file shared by every issue holds what is owed [1].
  - Whether a typed yes counts as a way past is not decided [5].
  - Today no stop names a way past, and what is owed has no one home [6].
- Acceptance criteria:
  - Given a stop, when the person sees it, then it names its way past and what using it records [1]
  - Given a person who goes on past a stop, when they do, then one entry is kept in that issue's folder [1]
  - Given entries in two issues, when the person asks for what is owed, then both show in one list [1]
  - Must never: what is owed is kept in one file shared by every issue [1]
- Example: In a clinic's booking app, a developer goes on past the review stop; the list of what is owed shows "review skipped, issue 42: review before the release".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:37-38
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:4
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:52
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:34
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:27
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:44-46

# Feature: Choose which piece of work is worked next

Recommended: R37, from a document

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
Garura chooses which piece of work is worked next, so a person no longer reads the open work and chooses by hand [1] [2].

## Context
- Who: the product chooses; anyone on the team sees the choice [1] [3].
- Depends on: none.
- Read first: bi-25; Set the status of each item and of its plan in one approved session.
- Out of scope: setting a plan's direction or an item's status, which a person does; doing the work chosen [4].

## Expectation
- What the person sees and enters: the piece of work chosen to be worked next [1].
- When it is refused: never.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - There is one work list, the plan; no second list of what comes next may disagree with it [5].
  - A plan's direction is a direction, not a rank: several plans may share a level [6].
  - Garura chooses by the issue's priority first, then by who reported it, or by any other field that says how important the issue is, as the person decided (Q14) [8].
  - Today nothing chooses: a person reads the plan and sets Now by hand [1] [2].
- Acceptance criteria:
  - Given a plan with open work, when the next piece of work is asked for, then Garura names one piece of that plan's open work [1]
  - Given two open issues of different priority, when the next piece of work is asked for, then Garura names the one of higher priority [8]
  - Given two open issues of the same priority, when the next piece of work is asked for, then Garura names the one whose reporter, or another field that says how important it is, ranks it higher [8]
  - Must never: the choice names work that is not on the plan [5]
  - Must never: choosing changes a status or the direction a person set [4]
- Example: The clinic's booking plan has the reminder and the cancel stories open; the reminder story has the higher priority, so Garura names it as next, and nobody reads the plan to choose.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:41
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:46
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:56
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:79
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:94
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:90
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:95
- [8] person: statement-2026-12-17-q14.md:1

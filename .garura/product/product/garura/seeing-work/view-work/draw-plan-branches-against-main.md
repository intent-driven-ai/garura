# Feature: Draw each plan's branch against main

Recommended: R36, from a document

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
A person sees each plan's branch against main, with the commits it is ahead and behind, so they know which plan is on which branch [1] [2].

## Context
- Who: anyone on the team; the technical lead checks which plan is on which branch [3].
- Depends on: none.
- Read first: bi-25; Show one plan as a tree. A plan's branch is the line of work where the plan is changed while its work is in progress; main holds the finished work [4].
- Out of scope: cutting a plan's branch or landing it on main [5].

## Expectation
- What the person sees and enters: nothing to enter; each plan's branch drawn against main with the commits git counts ahead and behind, and each plan with no branch named as on main [1].
- When it is refused: never.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - The plan files and git are the only sources; the tracker is not read and no model is called [6] [7].
  - Today no command does this: the plays that showed plans, /list-plans and /view-plan, were removed [8] [9].
- Acceptance criteria:
  - Given a plan whose branch is 3 commits ahead of main and 1 behind, when drawn, then its branch shows 3 ahead and 1 behind [1]
  - Given a plan with no branch, when drawn, then it is named as on main [1]
  - Must never: drawing the branches changes a branch, a commit or a plan file [6] [10]
  - Must never: a count comes from anywhere but git [1] [7]
- Example: The clinic's booking plan sits on its own branch, 3 ahead and 1 behind main; the payments plan has no branch and is named as on main.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:35
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:13-16
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:56
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:10
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:74
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:67
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:87
- [8] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:88
- [9] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:101
- [10] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:81

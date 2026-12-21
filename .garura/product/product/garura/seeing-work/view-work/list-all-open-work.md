# Feature: List every open issue with a branch or a plan

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
The view of all open work is one table of every open issue that has a branch or a plan, and leaves out every closed one.

## Context
- Who: anyone on the team who types /view-work all [1].
- Depends on: A2.
- Read first: Name the next command from the fixed table.
- Out of scope: issues with neither a branch nor a plan.

## Expectation
- What the person sees and enters: a table with the issue's number, its title, its open tasks or "no plan", the last command run and when or "none", and the next command or "nothing left" [2].
- When it is refused:
  - See all open work > nothing open
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - An issue is in the table when a branch named with its number, here or on the remote, or the plan here, holds it [3] [4] (proven by [5]).
  - Which issues are open comes from one list of the tracker's open issues; a closed one, or one the tracker does not hold, is left out [6] (proven by [5]).
  - Each row is the same view as the issue's own, read from its branch [7].
- Acceptance criteria:
  - Given #42 with a plan and a build run, when the person types /view-work all, then its row reads "#42, Book a visit, 1, build-work (20261210-0900), /build-work" [2] (proven by [5])
  - Given the branch fix/44-typo with no plan, when listed, then #44 shows "no plan" and /shape-work [3] (proven by [5])
  - Given the branch of #45 and #45 closed, when listed, then #45 is not in the table [6] (proven by [5])
  - Must never: a closed issue is listed while the tracker's list was read [6] (proven by [5])
  - Must never: an open issue with a branch or a plan is left out [3] (proven by [5])
- Example: Ravi types /view-work all; #42, #43 and #44 are listed, and #45, closed, is not.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/view-work/reference/ice.md:41
- [2] code: garura:core/components/commands/view-work/scripts/view.py:475-487
- [3] code: garura:core/components/commands/view-work/scripts/view.py:389-394
- [4] code: garura:core/components/commands/view-work/scripts/view.py:252-269
- [5] test: garura:core/components/commands/view-work/scripts/test_view.py:392-408
- [6] code: garura:core/components/commands/view-work/scripts/view.py:396-403
- [7] code: garura:core/components/commands/view-work/scripts/view.py:404-407

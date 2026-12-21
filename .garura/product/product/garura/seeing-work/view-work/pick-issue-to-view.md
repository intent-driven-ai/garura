# Feature: Pick the issue the view shows

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
The view shows the issue the person typed, else the branch's issue, else the issue the branch's plan names, and never one nobody named.

## Context
- Who: anyone on the team, at a terminal in the repository, on any branch [1].
- Depends on: A2.
- Read first: the capability's rules.
- Out of scope: the view of all open work; a product's open work.

## Expectation
- What the person sees and enters: nothing, an issue number (#42), all, or a product's name; a word that is not all and not a number is a product [2].
- When it is refused:
  - See one issue's work > no current issue
  - See one issue's work > not a repository
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - The branch's issue is the number in its name, as in feature/42-bookings [3] (proven by [4]).
  - A branch whose name holds no number gives the issue its plan names [5].
  - A typed issue whose plan is not here is read from its own branch, the local one before the remote one [6] [7] (proven by [8]).
  - A plan here that names another issue is never read as this issue's [9].
- Acceptance criteria:
  - Given the branch feature/42-bookings, when the person types /view-work, then the view is of #42 [3] (proven by [4])
  - Given the branch main and the plan of #42 only on its own branch, when the person types /view-work #42, then its tasks are read from that branch [6] (proven by [8])
  - Given a branch with no number whose plan names #7, when the person types /view-work, then the view is of #7 [5] (not proven by a test)
  - Must never: a plan that names another issue is shown as this issue's plan [9] (not proven by a test)
  - Must never: a view is shown of an issue the person did not type and the branch does not hold [10] (proven by [11])
- Example: Priya is on main and types /view-work #42; the view reads the plan of #42 from feature/42-bookings and shows one task open.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/view-work/reference/ice.md:29
- [2] code: garura:core/components/commands/view-work/SKILL.md:16-22
- [3] code: garura:core/components/commands/view-work/scripts/view.py:367-370
- [4] test: garura:core/components/commands/view-work/scripts/test_view.py:288-306
- [5] code: garura:core/components/commands/view-work/scripts/view.py:371-374
- [6] code: garura:core/components/commands/view-work/scripts/view.py:379-384
- [7] code: garura:core/components/commands/view-work/scripts/view.py:252-269
- [8] test: garura:core/components/commands/view-work/scripts/test_view.py:328-333
- [9] code: garura:core/components/commands/view-work/scripts/view.py:303-307
- [10] code: garura:core/components/commands/view-work/scripts/view.py:375-378
- [11] test: garura:core/components/commands/view-work/scripts/test_view.py:335-340

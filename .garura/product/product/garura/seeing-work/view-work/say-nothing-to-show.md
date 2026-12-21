# Feature: Say plainly when there is nothing to show

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
A view with nothing to show prints one plain sentence that names the command to type, never a blank screen or an error.

## Context
- Who: anyone on the team who types /view-work [1].
- Depends on: none.
- Read first: Pick the issue the view shows.
- Out of scope: a view that has something to show.

## Expectation
- What the person sees and enters: the one sentence and nothing more; with the view of all open work, also each note [2] [3].
- When it is refused:
  - See one issue's work > no current issue
  - See all open work > nothing open
  - See one product's open work > nothing open for it
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - The run ends well, as a printed view, when the view is empty [4] (proven by [5] [6]).
  - The sentence names how to go on: /view-work #<n> or /view-work all, or /shape-work [7] [8].
- Acceptance criteria:
  - Given a branch with no number and no plan, when the person types /view-work, then the sentence says there is no current issue and names /view-work all [7] (proven by [5])
  - Given no open issue with a branch or a plan, when the person types /view-work all, then the sentence says so [8] (proven by [6])
  - Must never: an empty view prints a blank screen [1] (proven by [5] [6])
  - Must never: an empty view ends as an error [4] (proven by [5] [6])
- Example: Ravi is on main with no plan and types /view-work; he reads that there is no current issue and to type /view-work #<n> or /view-work all.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/view-work/reference/ice.md:17-18
- [2] code: garura:core/components/commands/view-work/SKILL.md:57-60
- [3] code: garura:core/components/commands/view-work/scripts/view.py:476-477
- [4] code: garura:core/components/commands/view-work/scripts/view.py:34
- [5] test: garura:core/components/commands/view-work/scripts/test_view.py:335-340
- [6] test: garura:core/components/commands/view-work/scripts/test_view.py:436-440
- [7] code: garura:core/components/commands/view-work/scripts/view.py:375-378
- [8] code: garura:core/components/commands/view-work/scripts/view.py:410-413

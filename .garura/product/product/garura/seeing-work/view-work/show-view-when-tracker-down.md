# Feature: Show the view from the files when the tracker is down

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
When the tracker cannot be reached, the view names it and prints all it can from the files and git, guessing nothing the tracker would have said.

## Context
- Who: the product, a script, for the person who typed /view-work [1].
- Depends on: Q13.
- Read first: the capability's rules.
- Out of scope: reaching the tracker again.

## Expectation
- What the person sees and enters: the view with "(title not read)" in place of the title, and the note "The tracker could not be reached: <why>" [2] [3].
- When it is refused:
  - Read the tracker > cannot be reached
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - The tasks, the runs, the questions and what is owed still print from the files [3] (proven by [4]).
  - In the view of all open work every branch and plan is listed, as no list of open issues could be read, so an issue closed since may be listed (Q13) [5] (proven by [6]).
- Acceptance criteria:
  - Given the tracker down, when the person views #42, then its tasks print and the title reads "(title not read)" [3] (proven by [4])
  - Given the tracker down, when the person types /view-work all, then #42 is listed with the note [5] (proven by [6])
  - Must never: a title, a review or a verdict is shown that was not read [7] (proven by [4])
  - Must never: the run stops because the tracker is down [3] (proven by [4] [6])
- Example: the tracker is down; Priya types /view-work all and sees #42, "(title not read)", one open task, and the note.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/view-work/reference/ice.md:45
- [2] code: garura:core/components/commands/view-work/scripts/view.py:435
- [3] code: garura:core/components/commands/view-work/scripts/view.py:340-341
- [4] test: garura:core/components/commands/view-work/scripts/test_view.py:342-349
- [5] code: garura:core/components/commands/view-work/scripts/view.py:396-406
- [6] test: garura:core/components/commands/view-work/scripts/test_view.py:410-417
- [7] code: garura:core/components/commands/view-work/SKILL.md:53-55

# Feature: List what is still owed

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
The view lists each review finding a person accepted instead of fixing, and a quality guard that was off, so that what is owed stays in sight.

## Context
- Who: the product, a script, for the person who typed /view-work [1].
- Depends on: none.
- Read first: Show where the pull request stands.
- Out of scope: accepting a finding, which the review does.

## Expectation
- What the person sees and enters: under "Owed (accepted in the review, not fixed):", one line for each finding: its id, its place, what is wrong, who accepted it, the date, why, and until when or that the acceptance ended; under "Not checked, and owed:", "The quality guard was off" [2] [3].
- When it is refused: nothing is refused.
- What the product keeps: nothing; it reads the acceptances of findings and the verdict, as DATA.md names them [4].
- What it sends: nothing.
- Rules:
  - Acceptances are read from the issue's record and the pull request's comments; the newest of each finding counts [4] [5] (proven by [6]).
  - The quality guard was off when the newest review says so, or, with no review that says, when the project's setting turns it off [7] (proven by [8]).
- Acceptance criteria:
  - Given finding F1 accepted by the owner on 13 December because it ships, when viewed, then it is listed with all of these [3] (proven by [6])
  - Given the project's quality guard turned off and no review, when viewed, then it is listed as not checked, and owed [7] (proven by [8])
  - Must never: an accepted finding leaves the view while the issue is open [4] (proven by [6])
  - Must never: an acceptance whose end date passed reads as still in force [3] (not proven by a test)
- Example: the owner accepted F1, "the total is wrong", on #42; the view lists it as owed and names /merge-work next.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/view-work/reference/ice.md:46
- [2] code: garura:core/components/commands/view-work/scripts/view.py:466-469
- [3] code: garura:core/components/commands/_shared/review_record.py:171-177
- [4] code: garura:core/components/commands/view-work/scripts/view.py:319-331
- [5] code: garura:core/components/commands/_shared/review_record.py:126-134
- [6] test: garura:core/components/commands/view-work/scripts/test_view.py:240-260
- [7] code: garura:core/components/commands/_shared/review_record.py:115-123
- [8] test: garura:core/components/commands/view-work/scripts/test_view.py:308-318

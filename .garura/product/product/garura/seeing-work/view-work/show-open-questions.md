# Feature: Show the open questions of the work

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
The view lists each question of the issue that nobody answered, or whose answer was put off, and each open question of its plan.

## Context
- Who: the product, a script, for the person who typed /view-work [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: answering a question; the questions of the product model.

## Expectation
- What the person sees and enters: under "Open questions:", one line for each question, else "none." [2].
- When it is refused: nothing is refused.
- What the product keeps: nothing; it reads the open questions of the work, as DATA.md names them [3].
- What it sends: nothing.
- Rules:
  - A question of the issue is open when it has no answer, or when its decision is "deferred" [3] (proven by [4]).
  - Each bullet under the plan's Open questions is open, apart from a bullet that says none or nothing [3] (proven by [4]).
- Acceptance criteria:
  - Given a question with no answer and one answered, when viewed, then only the first is listed [3] (proven by [4] [5])
  - Given a question answered and then deferred, when viewed, then it is listed [3] (not proven by a test)
  - Given a plan whose Open questions says "None", when viewed, then "none." is shown [2] [3] (not proven by a test)
  - Must never: an answered question is listed as open [3] (proven by [5])
  - Must never: a bullet that says none is listed as a question [3] (not proven by a test)
- Example: #42 asks "How many clinics at launch?" with no answer and "Are refunds in?" answered No; the view lists only the first.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/view-work/SKILL.md:35-36
- [2] code: garura:core/components/commands/view-work/scripts/view.py:470
- [3] code: garura:core/components/commands/view-work/scripts/view.py:124-141
- [4] test: garura:core/components/commands/view-work/scripts/test_view.py:223-226
- [5] test: garura:core/components/commands/view-work/scripts/test_view.py:288-306

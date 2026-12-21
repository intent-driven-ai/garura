# Feature: Show what a person approved

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
The view lists each yes a person gave at a stop of the issue's commands, with who, where, when and their words.

## Context
- Who: the product, a script, for the person who typed /view-work [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: asking for a yes.

## Expectation
- What the person sees and enters: under "Approved:", one line each: 'the owner approved at /shape-work on 2026-12-13: "yes, go"' [2] (proven by [3]).
- When it is refused: nothing is refused.
- What the product keeps: nothing; it reads the approvals of the issue, here or on its branch [4].
- What it sends: nothing.
- Rules:
  - The list shows only when there is at least one yes [2].
  - A yes given at /learn-work counts as the work learned from, for the next command [5] (proven by [3]).
- Acceptance criteria:
  - Given a yes at /shape-work kept for #42, when viewed, then it is listed with who, the date and the words [2] (proven by [3])
  - Given no yes kept, when viewed, then no "Approved:" part is shown [2] (not proven by a test)
  - Must never: a yes is listed that is not kept for the issue [4] (not proven by a test)
  - Must never: a person's words are changed in the list [2] (proven by [3])
- Example: the owner said "yes, go" at /shape-work of #42 on 13 December; the view lists it word for word.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/view-work/reference/ice.md:43
- [2] code: garura:core/components/commands/view-work/scripts/view.py:464-465
- [3] test: garura:core/components/commands/view-work/scripts/test_view.py:308-318
- [4] code: garura:core/components/commands/view-work/scripts/view.py:347
- [5] code: garura:core/components/commands/view-work/scripts/view.py:348-352

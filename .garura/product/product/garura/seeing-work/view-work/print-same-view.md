# Feature: Print the view by script, the same every time

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
A script prints the view and the command shows it word for word, so the same files and tracker answers always print the same text and no model words any part of it.

## Context
- Who: the product, a script, and the command that shows its output [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: what the view holds, which each other feature says.

## Expectation
- What the person sees and enters: the script's output, then one line in plain words: the next command and why [1].
- When it is refused: nothing is refused.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - No model builds the view [2] [3] (proven by [4]).
  - The command never fills in a title, a review or a verdict the script could not read [5].
  - A machine-readable form of the view gives the row of the table too [6] [7].
- Acceptance criteria:
  - Given the same files and tracker answers, when the view is printed twice, then the two texts are the same [2] [3] (proven by [4])
  - Given the person asks why, when the command answers, then it quotes the row the script named [6] (not proven by a test)
  - Must never: the command shows its own summary in place of the script's output [1] (not proven by a test)
  - Must never: a fact the script printed as not read is filled in [5] (not proven by a test)
- Example: Priya types /view-work twice in a minute on #42; both views read the same, word for word.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/view-work/SKILL.md:62-66
- [2] document: garura:core/components/commands/view-work/reference/ice.md:10-11
- [3] code: garura:core/components/commands/view-work/scripts/view.py:30-31
- [4] test: garura:core/components/commands/view-work/scripts/test_view.py:351-355
- [5] code: garura:core/components/commands/view-work/SKILL.md:53-55
- [6] code: garura:core/components/commands/view-work/SKILL.md:49-51
- [7] code: garura:core/components/commands/view-work/scripts/view.py:507-508

# Feature: Give back the files a person left out

Serves: bi-20   ·   Stage: confirmed - 2026-12-21

## Intent
What the person leaves out of the work is set aside for the review and the merge, and comes back as it was at the end, however the run ends, never over a newer edit.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: bi-20.
- Out of scope: deciding which files are left out.

## Expectation
- What the person sees and enters: nothing when every file came back; else which file stayed as it is now and where their copy is [2] [3].
- When it is refused:
  - Give back what was left out > changed meanwhile
- What the product keeps: a copy of each file set aside, with its state and the commit it was at [4].
- What it sends: nothing.
- Rules:
  - The files come back at the end of every run, also one that stopped on the review's findings or on an error [1].
  - A file that changed meanwhile, by the merge or by the person, is not written over; it and its copy both stay [2] (proven by [5] [6]).
  - A run that broke off gives its files back when the next run starts [7] (proven by [8]).
  - Setting a file aside twice loses neither copy [9] (proven by [10]).
  - After the merge the tree is clean, apart from what the person left out [11].
- Acceptance criteria:
  - Given a file left out, when the run ends, then it is back as it was [2] (proven by [12])
  - Given a run that broke off, when the next run starts, then the files are back [7] (proven by [8])
  - Must never: a file the merge changed is written over by its copy [2] (proven by [5])
  - Must never: a copy is lost when a file is set aside twice [9] (proven by [10])
- Example: draft.md is left out of #42; it is back after the merge. Had the person edited it meanwhile, it stays as they left it and the reply names the copy.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/merge-work/reference/left-behind.md:27-29
- [2] code: garura:core/components/commands/merge-work/scripts/left_behind.py:23-28
- [3] code: garura:core/components/commands/merge-work/scripts/left_behind.py:272-277
- [4] code: garura:core/components/commands/merge-work/scripts/left_behind.py:227-246
- [5] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:175-184
- [6] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:185-197
- [7] code: garura:core/components/commands/merge-work/scripts/left_behind.py:146
- [8] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:223-238
- [9] code: garura:core/components/commands/merge-work/scripts/left_behind.py:218-224
- [10] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:206-215
- [11] code: garura:core/components/commands/merge-work/SKILL.md:112-113
- [12] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:163-174

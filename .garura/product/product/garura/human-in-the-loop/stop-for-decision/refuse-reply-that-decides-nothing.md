# Feature: Refuse a reply that decides nothing

Serves: bi-32   ·   Stage: confirmed - 2026-12-21

## Intent
A polite reply that hands the choice back is never taken for a yes, and the person is asked again with what each choice changes.

## Context
- Who: the person who answers a stop, in the coding agent at the project [1].
- Depends on: A7.
- Read first: bi-32; the rules of this capability.
- Out of scope: a correction or a drop, which each command handles in its own loop (C1 to C13).

## Expectation
- What the person sees and enters: a reply in their own words, of any length [1].
- When it is refused:
  - Record the answer at a stop > it decides nothing
- What the product keeps: nothing for a refused reply [1].
- What it sends: nothing; the command asks again [1].
- Rules:
  - A reply decides nothing when it is empty, or when its words, with case and marks set aside, are exactly one of: sounds good, whatever you think, looks reasonable, looks good, i guess, maybe, sure, fine, up to you, your call, you decide, if you think so [2] [3].
  - The same holds for the yes to risky work and the answer about files nobody can place [4].
- Acceptance criteria:
  - Given the reply "Sounds good!", when it is recorded, then nothing is recorded and the command is told to ask again [2] (proven by [5])
  - Given an empty reply, when it is recorded, then nothing is recorded [2] (proven by [5])
  - Must never: "whatever you think" is kept as an approval [2] (proven by [5])
  - Must never: a refused reply reaches the issue's approvals [1] (not proven by a test)
- Example: at the plan's stop the tech lead types "sure"; the command shows what each choice changes and asks again; the tech lead types "yes, plan it" and that is kept.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/run_check.py:510-511
- [2] code: garura:core/components/commands/_shared/run_check.py:156-157
- [3] code: garura:core/components/commands/_shared/run_check.py:184-185
- [4] code: garura:core/components/commands/_shared/run_check.py:548-549
- [5] test: garura:core/components/commands/_shared/test_run_check.py:203-207

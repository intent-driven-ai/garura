# Feature: Say what was checked and what was not

Serves: bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
The verdict names, in plain words, what was checked and what was not, so a pass never reads as more than was checked.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: Give one verdict per lens and overall.
- Out of scope: why a lens was skipped (Skip a lens it cannot check).

## Expectation
- What the person sees and enters: "Checked:" and "Not checked:" lines under the table, each lens in words, such as "speed and size", with its reason [1] [2].
- When it is refused: never.
- What the product keeps: what was checked and what was not, in the QA verdict and in the issue's status, so the sign-off finds them with no run record [3] (proven by [4]).
- What it sends: nothing.
- Rules:
  - Not checked lists each lens skipped or incomplete, and each lens not in the plan [1] (proven by [5]).
  - When something was not checked, a passing heading says "pass, for what was checked" [2] (proven by [5]).
  - Where only the "Must never" lines ran, Checked says so [1] (proven by [6]).
  - With the hidden tests off, the reply says that first [7].
- Acceptance criteria:
  - Given the hidden tests off and speed not set, when the comment is written, then Not checked names both with their reasons [1] (proven by [5])
  - Given every planned lens checked, when the comment is written, then no Not checked line shows [1] (proven by [5])
  - Must never: a pass reads as a full pass while a lens was left out [2] (proven by [5])
  - Must never: the project's own tests are called the hidden check [1] (proven by [8])
- Example: at light, #42's comment reads "QA verdict for #42: pass, for what was checked", then "Not checked: what each feature does, by hidden tests the builder never saw (not run: hidden tests are off at light)".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/scripts/verdict.py:138-148
- [2] code: garura:core/components/commands/validate-work/scripts/verdict.py:151-158
- [3] code: garura:core/components/commands/validate-work/scripts/verdict.py:253-260
- [4] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:198-204
- [5] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:136-157
- [6] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:153-163
- [7] code: garura:core/components/commands/validate-work/SKILL.md:126-128
- [8] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:159-168

# Feature: Name what the eval acts on, from the names alone

Serves: bi-10   ·   Stage: confirmed - 2026-12-21

## Intent
Each name the hidden eval uses, such as [the booking command], gets the exact value the build gives it, from someone who never sees a step of the eval.

## Context
- Who: a test engineer, an agent started fresh for this job [1].
- Depends on: none.
- Read first: bi-10.
- Out of scope: running the eval.

## Expectation
- What the person sees and enters: nothing.
- When it is refused: never.
- What the product keeps: the names map, as DATA.md names it [2].
- What it sends: nothing.
- Rules:
  - A script lists each name the eval uses with the line that says what it stands for, and no step and no expected result [3] (proven by [4] [5]).
  - The test engineer reads each value from the technical design, the README or the code's ways in; a name that sets something up gets the command that sets it up [6].
  - A name it leaves out fails the steps that use it; the command never fills in a value itself [1] (proven by [7]).
- Acceptance criteria:
  - Given an eval that uses two names, when the names are listed, then each comes with what it stands for [3] (proven by [4])
  - Given a name with no value in the map, when the eval runs, then each scenario that uses it fails and names it [1] (proven by [7])
  - Must never: the test engineer is given a step or an expected result of the eval [3] (proven by [5])
  - Must never: the command writes a value of the map itself [1] (not proven by a test)
- Example: the eval names [the greet command]; the test engineer maps it to "python3 greet.py" from the design; a name it could not settle fails its scenarios.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/SKILL.md:48-53
- [2] code: garura:core/components/commands/validate-work/scripts/run_eval.py:10-13
- [3] code: garura:core/components/commands/validate-work/scripts/run_eval.py:413-423
- [4] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:230-237
- [5] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:266-274
- [6] code: garura:core/components/agents/test-engineer.md:75-80
- [7] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:175-180

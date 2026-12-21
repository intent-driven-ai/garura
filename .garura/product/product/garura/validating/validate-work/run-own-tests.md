# Feature: Run the project's own tests when the hidden tests are off

Serves: bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
When the hidden tests are off, the project's own test suite runs once, so something still checks what the features do, and it is never called a hidden check.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: the capability's rules, Q10.
- Out of scope: the hidden eval.

## Expectation
- What the person sees and enters: "the project's own tests, n passed", or the suite's last words when it fails [2] [3].
- When it is refused:
  - Plan the lenses > no test command
  - Run the project's own tests > ran none
  - Run the project's own tests > cannot start
  - Run the project's own tests > too long
- What the product keeps: their result, as DATA.md names it [1].
- What it sends: nothing.
- Rules:
  - They are planned when the hidden tests are off and the functional lens is in the plan, beside any other lens; a run where the person named only other lenses leaves them out [4] (proven by [5]) (Q10).
  - The command is the test command the technical design names; it runs once, on a fresh copy, for at most 30 minutes [1] [6].
  - A suite that ends well but says some failed is a fail; one that ran no test is incomplete [1] (proven by [7] [8]).
  - A failing suite fails the whole verdict [9] (proven by [10]).
- Acceptance criteria:
  - Given the hidden tests off and a test command, when planned, then the project's own tests are planned [4] (proven by [11])
  - Given a suite that says "2 failed, 10 passed" and ends with 0, when run, then it fails [1] (proven by [7])
  - Must never: the project's own tests are reported as the hidden check [12] [2] (proven by [13])
  - Must never: a number of passed tests is made up [14] (proven by [15])
- Example: at light, #42's suite runs and the verdict reads "the project's own tests, 12 passed".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/scripts/own_tests.py:49-68
- [2] code: garura:core/components/commands/validate-work/scripts/verdict.py:145-147
- [3] code: garura:core/components/commands/validate-work/scripts/verdict.py:174-176
- [4] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:114-133
- [5] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:202-211
- [6] code: garura:core/components/commands/validate-work/scripts/own_tests.py:76
- [7] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:51-52
- [8] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:58-60
- [9] code: garura:core/components/commands/validate-work/SKILL.md:61-63
- [10] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:170-185
- [11] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:213-226
- [12] document: garura:core/components/commands/validate-work/reference/ice.md:60
- [13] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:33-42
- [14] code: garura:core/components/commands/validate-work/scripts/own_tests.py:39-46
- [15] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:44-49

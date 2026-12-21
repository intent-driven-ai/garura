# Feature: Give one verdict per lens and overall, by script

Serves: bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
One script turns each lens's result into pass, fail, incomplete or skipped with its reason, and into one overall verdict, so the same results always give the same verdict.

## Context
- Who: the product, a script; never the command [1].
- Depends on: none.
- Read first: bi-21, the capability's rules.
- Out of scope: posting it; what each lens checks.

## Expectation
- What the person sees and enters: a table of each lens, its verdict and why, and the overall verdict in the heading [2].
- When it is refused:
  - Give the verdict > no answer
- What the product keeps: the QA verdict, as DATA.md names it [3].
- What it sends: nothing.
- Rules:
  - Overall it fails when any lens fails; else it is incomplete when a lens is incomplete, or when the functional lens was planned and skipped; else it passes when any lens passed; else it is skipped [4] (proven by [5]).
  - A functional lens a person turned off is not waited for [4] (proven by [6]).
  - A result older than this run's plan is no result of this run [7] (proven by [8]).
  - An accessibility or security lens is judged on its findings alone: the areas its auditor says it did not check reach neither the verdict nor the comment, suspected defect D16 [9] [10].
- Acceptance criteria:
  - Given a passing eval and a High security finding, when judged, then security fails and so does the whole [4] (proven by [11])
  - Given the functional lens incomplete and security passing, when judged, then the whole is incomplete [4] (proven by [5])
  - Given an answer that cannot be read, when judged, then its lens is incomplete [12] (proven by [13])
  - Must never: the whole reads pass while a lens failed [4] (proven by [5])
  - Must never: a result from an earlier run decides this one [7] (proven by [8])
- Example: functional passes, speed is skipped for want of a number, security passes; #42's verdict is "pass, for what was checked".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/SKILL.md:88-96
- [2] code: garura:core/components/commands/validate-work/scripts/verdict.py:154-157
- [3] code: garura:core/components/commands/validate-work/scripts/verdict.py:211-216
- [4] code: garura:core/components/commands/validate-work/scripts/verdict.py:107-114
- [5] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:76-82
- [6] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:128-134
- [7] code: garura:core/components/commands/validate-work/scripts/verdict.py:184-189
- [8] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:187-196
- [9] code: garura:core/components/commands/validate-work/scripts/verdict.py:102-104
- [10] code: garura:core/components/commands/validate-work/scripts/verdict.py:206-208
- [11] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:206-215
- [12] code: garura:core/components/commands/validate-work/scripts/verdict.py:83-85
- [13] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:217-226

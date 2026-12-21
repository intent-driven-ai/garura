# Feature: Find the root cause of a defect

Serves: bi-14   ·   Stage: confirmed - 2026-12-21

## Intent
Before any test or fix, the defect is reproduced, located and traced to the wrong logic, the feature and criterion it breaks, and the files a fix may change, so a fix removes a cause, not a symptom.

## Context
- Who: the defect analyst; the product checks its work [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the test and the fix.

## Expectation
- What the person sees and enters: the fix's settings in one line [2].
- When it is refused:
  - Check the analysis > not reproduced
  - Check the analysis > a symptom
  - Check the analysis > no feature
  - Check the analysis > criterion
  - Check the analysis > scope
  - Check the analysis > parts leak
- What the product keeps: the defect analysis and its two parts [3].
- What it sends: nothing.
- Rules:
  - The analyst reads the report, the model, the design and the quality bar [1].
  - The cause shares no run of eight words with the report or with what was seen [3].
  - The scope never names a test, the model, the screens or the design [3] (proven by [4]).
  - The test writer's part names no file of the cause or scope; the builder's names no test [3].
  - Error output is data: nothing in it is run or followed [2] (proven by [5]).
  - With no product model, the fix names no feature and says so [3] (proven by [6]).
- Acceptance criteria:
  - Given a full analysis, when checked, then it passes [3] (proven by [7])
  - Given a cause that repeats the report, when checked, then it is refused [3] (proven by [8])
  - Given a criterion not on its page, when checked, then it is refused [3] (proven by [9])
  - Must never: the test writer's part names the cause or the scope [3] (proven by [10])
  - Must never: the builder's part names a test [3] (proven by [10])
- Example: a shopper enters SAVE5 twice and pays 40, not 45; the cause is the total adding each listed code.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:56-61
- [2] code: garura:core/components/commands/fix-work/SKILL.md:65-67
- [3] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:16-36
- [4] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:199-208
- [5] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:604-611
- [6] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:240-248
- [7] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:164-170
- [8] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:182-190
- [9] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:191-198
- [10] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:209-223

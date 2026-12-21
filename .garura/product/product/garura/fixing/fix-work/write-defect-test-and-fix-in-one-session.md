# Feature: Write the defect's test and the fix in one session

Serves: bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
At light, one builder writes the defect's test, sees it fail, freezes it and then makes the fix, so a quick fix still shows the defect first.

## Context
- Who: the builder [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: a separate test writer, at standard and deep.

## Expectation
- What the person sees and enters: nothing.
- When it is refused:
  - Check the test fails > passes
  - Check the fix > test changed
- What the product keeps: the red result and the frozen tests [1].
- What it sends: nothing.
- Rules:
  - One builder writes both where checks.test-writer is same: at light, unless the person set it; separate at standard and deep [2].
  - A defect that touches something risky gets the standard values at light, so a separate writer [3].
  - No test writer starts [1] (proven by [4]).
  - The red check and the freeze come before the fix, and no test changes after the freeze [5].
  - A check that fails goes back to it, within the rounds [1].
- Acceptance criteria:
  - Given light, when a defect is fixed, then the analyst and one builder start, and no test writer [1] (proven by [4])
  - Given a test changed after the freeze, when checked, then it is refused [6] (proven by [7])
  - Given a risky defect at light, when the settings are decided, then the test writer is separate [3] (not proven by a test)
  - Must never: the fix comes before the red result [5] (not proven by a test)
  - Must never: a test writer starts where checks.test-writer is same [1] (proven by [4])
- Example: at light a builder writes the twice-entered code test, sees it fail, freezes it and fixes the total.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:80-83
- [2] code: garura:core/config.yaml:82-84
- [3] code: garura:core/components/commands/_shared/depth.py:12-19
- [4] test: garura:core/components/commands/fix-work/scripts/test_run_manifest.py:31-40
- [5] code: garura:core/components/commands/fix-work/reference/build-request.md:1-5
- [6] code: garura:core/components/commands/fix-work/scripts/check_scope.py:101-111
- [7] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:408-417

# Feature: Write the tests and the code in one session

Serves: bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
At light, one builder writes the task's failing tests, sees them fail and then writes the code, and no test may change after it failed, so the tests still decide when the task is done.

## Context
- Who: the builder [1].
- Depends on: none.
- Read first: the capability's rules; Write the failing tests first.
- Out of scope: a separate test writer, at standard and deep.

## Expectation
- What the person sees and enters: nothing.
- When it is refused:
  - Check the tests fail > a test that passes
  - End the task > a test changed
- What the product keeps: the red result with the fingerprint of each test file; the green result says whether the tests are unchanged [2].
- What it sends: nothing.
- Rules:
  - One builder writes both where checks.test-writer is same: at light, unless the person set it; separate at standard and deep [3].
  - At light a risky task gets the standard value, so a separate writer [4].
  - No test writer starts [1] (proven by [5]).
  - The green check compares each test file with its fingerprint at red [2] (proven by [6]).
- Acceptance criteria:
  - Given light, when a task is built, then one builder and no test writer start [1] (proven by [5])
  - Given a test changed after red, when green is checked, then it fails and names the file [2] (proven by [6])
  - Given a test changed after red, when the task ends, then nothing is committed [7] (proven by [8])
  - Must never: the code comes before the red result [1] (proven by [8])
  - Must never: a test is changed after it failed and the task still ends [7] (proven by [8])
- Example: at light a builder writes two tests for adding a reminder, sees them fail, writes the code; it edits one test to pass, and green fails until that edit is undone.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:89-90
- [2] code: garura:core/components/commands/build-work/scripts/run_checks.py:38-40
- [3] code: garura:core/components/commands/_shared/settings.py:39
- [4] code: garura:core/components/commands/_shared/depth.py:12-14
- [5] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:46-64
- [6] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:109-123
- [7] code: garura:core/components/commands/build-work/scripts/task_step.py:155-156
- [8] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:65-74

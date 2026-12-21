# Feature: Show the defect with a test that fails first

Serves: bi-14, bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
Before any fix, a test writer who never learns the cause writes a test through the product's own interface that fails on today's code because of the defect, and the product sees it fail and freezes it.

## Context
- Who: the test writer, at standard and deep; the product runs the test [1].
- Depends on: none.
- Read first: Write the defect's test and the fix in one session.
- Out of scope: the fix.

## Expectation
- What the person sees and enters: nothing.
- When it is refused:
  - Check the test fails > passes
  - Check the test fails > did not run
- What the product keeps: the red result; each frozen test with its fingerprint [2] [3].
- What it sends: nothing.
- Rules:
  - The test writer gets only its part, the feature page and its capability page [1].
  - It corrects an existing test that expects the wrong result [4].
  - No test collected, or an import, syntax or compile error, is no red [2] (proven by [5]).
  - The result holds no line of the test's output [2] (proven by [6]).
  - A miss goes back to the writer once; a second miss stops the run [7].
- Acceptance criteria:
  - Given a test that fails on today's code, when checked, then the result is red [2] (proven by [8])
  - Given a test that passes today, when checked, then it is refused [2] (proven by [9])
  - Given an import error, when checked, then it did not run [2] (proven by [5])
  - Must never: the test writer gets the cause, the place or the scope [1] (proven by [10])
  - Must never: the builder sees a line of the test's output [2] (proven by [6])
- Example: the test enters SAVE5 twice on a 50.00 basket and expects 45.00; today it gets 40.00, so it is red, and it is frozen.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:85-87
- [2] code: garura:core/components/commands/fix-work/scripts/run_tests.py:9-18
- [3] code: garura:core/components/commands/fix-work/scripts/check_scope.py:12-13
- [4] code: garura:core/components/commands/fix-work/reference/test-request.md:2-3
- [5] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:333-338
- [6] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:339-347
- [7] code: garura:core/components/commands/fix-work/SKILL.md:89-93
- [8] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:321-326
- [9] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:327-332
- [10] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:612-618

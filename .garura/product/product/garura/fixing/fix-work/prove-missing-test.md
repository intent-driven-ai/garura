# Feature: Prove a missing test by breaking the line it guards

Serves: bi-15   ·   Stage: confirmed - 2026-12-21

## Intent
For right code no test guards, a new test passes today and fails in a throwaway copy where a script broke the line that gives the behaviour, so it is shown to guard it.

## Context
- Who: the analyst names the line; the test writer writes the test; the product proves it [1].
- Depends on: none.
- Read first: Pick the review findings to fix.
- Out of scope: wrong behaviour, which is fixed as a defect.

## Expectation
- What the person sees and enters: nothing, unless the rounds run out.
- When it is refused:
  - Prove a guarding test > fails today
  - Prove a guarding test > stays green
  - Prove a guarding test > break does not run
- What the product keeps: the three results and the break [2].
- What it sends: nothing.
- Rules:
  - The analysis names the criterion and one line of product code as it reads, with what it reads broken, and an empty scope [3] (proven by [4]).
  - The test writer writes it at every setting and is never told the line or the break [1].
  - It passes on the code and an unchanged copy, then fails on the broken one; the copy is deleted [2] (proven by [5] [6]).
  - Red today makes it wrong behaviour [1] (proven by [7]).
  - Any change to product code fails the scope [1] (proven by [8]).
- Acceptance criteria:
  - Given a test that guards the line, when proved, then it is green on the code and red on the broken copy [2] (proven by [5])
  - Given a test that stays green on the broken copy, when proved, then it is refused [2] (proven by [6])
  - Given a test that fails today, when proved, then it is wrong behaviour [2] (proven by [7])
  - Must never: the break is made in the person's files [2] (proven by [5])
  - Must never: product code changes [1] (proven by [8])
- Example: no test says a refund is never more than was paid; the new one passes, and fails on the broken copy.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/reference/findings.md:35-53
- [2] code: garura:core/components/commands/fix-work/scripts/guard_check.py:8-23
- [3] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:27-31
- [4] test: garura:core/components/commands/fix-work/scripts/test_findings.py:234-250
- [5] test: garura:core/components/commands/fix-work/scripts/test_findings.py:211-215
- [6] test: garura:core/components/commands/fix-work/scripts/test_findings.py:216-220
- [7] test: garura:core/components/commands/fix-work/scripts/test_findings.py:221-225
- [8] test: garura:core/components/commands/fix-work/scripts/test_findings.py:251-262

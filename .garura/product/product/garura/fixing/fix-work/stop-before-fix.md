# Feature: Stop and ask before a fix that cannot go on

Serves: bi-14   ·   Stage: confirmed - 2026-12-21

## Intent
When the defect cannot be reproduced, needs a person's decision or a design change, or no feature covers it, the run stops with nothing changed and asks, or points to /specify-product, so nothing is fixed on a guess.

## Context
- Who: the defect analyst names the outcome; the person answers [1].
- Depends on: none.
- Read first: Find the root cause of a defect.
- Out of scope: a fix still failing after its rounds.

## Expectation
- What the person sees and enters: every question at once, each with its proposed answer and what it rests on; for a new need, the need in their words and /specify-product [2].
- When it is refused:
  - Fix a defect > a stop changed a file
- What the product keeps: the questions, in the issue's folder [2].
- What it sends: nothing.
- Rules:
  - A new need names the features read, and needs a product model [3] (proven by [4] [5]).
  - Cannot reproduce says what was tried [3] (proven by [6]).
  - Every stop has its reason, its question and an empty scope [3] (proven by [7]).
  - The answer reaches the analyst as data, never the chat [8].
- Acceptance criteria:
  - Given cannot reproduce with nothing tried, when checked, then it is refused [3] (proven by [6])
  - Given a new need, when checked, then it names the need and the features read, and no scope [3] (proven by [4])
  - Given a stopped run that changed a code file, when checked, then it fails [9] (proven by [10])
  - Must never: a defect nobody reproduced is fixed [11] (proven by [12])
  - Must never: a report is a new need with no product model [3] (proven by [5])
- Example: a visit shows on the wrong day on one phone only; the analyst cannot make it happen, says it tried three time zones, and asks which phone it was.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:62-63
- [2] code: garura:core/components/commands/fix-work/SKILL.md:125-131
- [3] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:256-270
- [4] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:224-233
- [5] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:234-239
- [6] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:249-258
- [7] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:259-269
- [8] code: garura:core/components/commands/fix-work/SKILL.md:26-33
- [9] code: garura:core/components/commands/fix-work/scripts/check_scope.py:85-89
- [10] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:431-439
- [11] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:177-178
- [12] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:171-181

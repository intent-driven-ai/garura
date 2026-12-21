# Feature: Show what is still owed

Serves: bi-23, bi-24   ·   Stage: confirmed - 2026-12-21

## Intent
Every review finding a person accepted instead of fixing, and a quality guard that was off, is collected once, shown on the page and written into the sign-off as still owed.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: Collect what happened in the merged work.
- Out of scope: fixing what is owed, or accepting a finding (/review-work, /fix-work).

## Expectation
- What the person sees and enters: a "Still owed" part on the page, one line each, or "Nothing is owed." [2].
- When it is refused: never.
- What the product keeps: each owed line as evidence: what, who accepted it, why and until when [1] [3].
- What it sends: the owed lines inside the sign-off comment, when one is posted [4].
- Rules:
  - Acceptances come from the pull request and the issue's record of accepted findings, each counted once [3] (proven by [5]).
  - A quality guard that was off when the change was reviewed is owed too [3] [6] (proven by [7]).
- Acceptance criteria:
  - Given a finding accepted on the pull request and in the issue's record, when collected, then it is owed once [3] (proven by [5])
  - Given a review run with the quality guard off, when collected, then that is owed [3] (proven by [7])
  - Given an owed finding, when the sign-off is posted, then it lists it as still owed [4] (proven by [8])
  - Must never: an owed finding is left off the page [2] [9] (proven by [10])
  - Must never: one acceptance is owed twice [3] (proven by [5])
- Example: F2 of #42 was accepted "until the next release"; the page and the sign-off both list it as still owed.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:20-21
- [2] code: garura:core/components/commands/learn-work/scripts/lessons.py:580-581
- [3] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:239-251
- [4] code: garura:core/components/commands/learn-work/scripts/record_uat.py:114-117
- [5] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:178-189
- [6] document: garura:core/components/commands/learn-work/reference/ice.md:56
- [7] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:136-148
- [8] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:101-110
- [9] code: garura:core/components/commands/learn-work/SKILL.md:65-73
- [10] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:142-153

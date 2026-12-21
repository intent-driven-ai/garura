# Feature: Report a problem found twice once

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
The same problem found by several reviewers is one finding, with the worst label and every finder named, so the verdict counts problems, not rows.

## Context
- Who: the product, over every reviewer's findings and the guard's hits [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: what each reviewer found.

## Expectation
- What the person sees and enters: one line for each problem, with its other places and "found by" each reviewer [2].
- When it is refused: never.
- What the product keeps: each finding of the review: its id, label, place, what is wrong, the fix, its other places and its finders [1] [2].
- What it sends: nothing.
- Rules:
  - Two findings are one problem when they name the same file, lines at most 10 apart or one names no line, and their words overlap once common words are dropped; a place named in the words counts [1] (proven by [3] [4] [5]).
  - Two problems one reviewer lists apart are never joined [1] (proven by [6] [7]).
  - The joined finding keeps the worst label and the words of its worst member [1].
- Acceptance criteria:
  - Given two reviewers reporting the same problem, when merged, then it is one finding naming both [1] (proven by [3])
  - Given the same words 11 lines apart, when merged, then they stay two [1] (proven by [8])
  - Must never: two problems one reviewer listed apart lose an id [1] (proven by [6])
  - Must never: the same words in two files are joined [1] (proven by [9])
- Example: the code reviewer and the security auditor both report the unchecked owner at refunds.py line 40; the comment shows one Required finding found by both.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/scripts/merge_findings.py:38-44
- [2] code: garura:core/components/commands/review-work/scripts/merge_findings.py:586-602
- [3] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:393-406
- [4] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:467-476
- [5] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:501-509
- [6] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:443-456
- [7] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:457-466
- [8] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:485-492
- [9] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:493-500

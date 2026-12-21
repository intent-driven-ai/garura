# Feature: Land nothing when the review asks for changes

Serves: bi-18   ·   Stage: confirmed - 2026-12-21

## Intent
When the review asks for changes, the run lands nothing and fixes nothing: it says what must be fixed and what to type next.

## Context
- Who: a developer or a tech lead reads it [1].
- Depends on: none.
- Read first: bi-18; the capability's rules.
- Out of scope: fixing a finding (/fix-work); accepting one, which is its own feature.

## Expectation
- What the person sees and enters: each must-fix finding in plain words, and the two ways on: fix them with /fix-work --finding and the ids, then /merge-work again; or accept them [1] [2].
- When it is refused:
  - Check it is ready > changes asked
  - Merge > not accepted
- What the product keeps: the must-fix findings no person accepted, each with its id, label, place and what is wrong [3].
- What it sends: nothing.
- Rules:
  - With the stop on and only must-fix findings in the way, the page says so first and the person may accept them there [1] [3].
  - With the stop off, the run stops here and points to /review-work --accept [1] (proven by [4]).
  - A failing check or a conflict is never accepted away [3] (proven by [5]).
  - The merge itself refuses while a must-fix finding stands that no person accepted [6] (proven by [7]).
- Acceptance criteria:
  - Given a verdict with F1 and F2 must-fix, when checked, then both are named as to be fixed or accepted [3] (proven by [8])
  - Given the stop off and a must-fix finding, when checked, then nothing can be accepted here [3] (proven by [4])
  - Must never: anything lands over a finding no one accepted [6] (proven by [7])
  - Must never: the run fixes a finding [9] (not proven by a test)
- Example: the review of #42 found F1, a Required finding about an export that skips a column; the run stops: "/fix-work --finding F1, then /merge-work again".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/merge-work/SKILL.md:54-56
- [2] document: garura:core/components/commands/merge-work/reference/ice.md:60
- [3] code: garura:core/components/commands/merge-work/scripts/ready_check.py:38-41
- [4] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:373-376
- [5] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:360-368
- [6] code: garura:core/components/commands/merge-work/scripts/merge_run.py:336-341
- [7] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:377-383
- [8] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:339-344
- [9] code: garura:core/components/commands/merge-work/SKILL.md:137

# Feature: Approve the merge on one page

Serves: bi-18, bi-19   ·   Stage: proposed

## Intent
Before anything lands, the person reads one page of what will land, its verdict, what nobody checked, what is owed and how to roll it back, and the merge waits for their explicit yes.

## Context
- Who: a developer or a tech lead types their answer [1].
- Depends on: none.
- Read first: bi-18; bi-19; the capability's rules.
- Out of scope: the files nobody can place; an issue in several repositories (fn-close-issue-when-all-landed).

## Expectation
- What the person sees and enters: one page, whole [10]: the title and base, the style and how many commits, that the branch is deleted and the issue closed, the verdict and the checks, what nobody checked, what is owed, the rollback part, every open question in full, and links to the pull request and the whole plan [2] [3] (proven by [4]).
- When it is refused:
  - Approve the merge > vague
  - Merge > no yes
  - Merge > new work
- What the product keeps: the person's words as typed, who and when, and the page they said yes to [5] [6].
- What it sends: nothing until the yes.
- Rules:
  - A script writes the page and another checks it; it is shown exactly as it is [1] [3] (proven by [4]).
  - "Sounds good" or "whatever you think" is no yes; the page is asked again [1].
  - A yes to another page, or to older work, is no yes [6] (proven by [7]).
  - With the stop off there is no page [1] (Q9).
- Acceptance criteria:
  - Given the stop on and a ready change, when the page is shown, then the merge waits for the yes [1] (proven by [8])
  - Given a yes, then a new commit pushed, when merged, then nothing lands [6] (proven by [7])
  - Must never: the merge happens with the stop on and no yes on record [6] (proven by [9])
  - Must never: a page the check refused is shown [1] (proven by [4])
- Example: "Approve: merge \"Monthly statements\" into main": a squash merge of 6 commits, approved, checks passing, nothing owed, roll back with one revert; the person types "yes, merge it".

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/merge-work/SKILL.md:69-84
- [2] code: garura:core/components/commands/merge-work/scripts/merge_run.py:47-51
- [3] document: garura:core/components/commands/merge-work/reference/ice.md:51-52
- [4] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:741-749
- [5] code: garura:core/components/commands/merge-work/scripts/merge_run.py:611-628
- [6] code: garura:core/components/commands/merge-work/scripts/merge_run.py:383-399
- [7] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:492-514
- [8] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:579-586
- [9] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:486-491
- [10] person: statement-2026-12-28.md:2

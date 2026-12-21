# Feature: Merge only the commit that was checked

Serves: bi-18, bi-19   ·   Stage: confirmed - 2026-12-21

## Intent
The merge lands exactly the head the last ready check read, in the project's style, and records the real merge commit, even after an error from the host.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: bi-18.
- Out of scope: the tidy-up after it.

## Expectation
- What the person sees and enters: that it landed, its merge commit, and that it recovered when the host erred [1] [2].
- When it is refused:
  - Merge > not accepted
  - Merge > no check
  - Merge > newer head
  - Merge > not ready
  - Merge > no yes
  - Merge > new work
  - Merge > host refused
  - Merge > closed
- What the product keeps: the merge, as DATA.md names it [2].
- What it sends: the merge, to the host [2].
- Rules:
  - The host gets the checked commit, so a push in between lands nothing [3] (proven by [4]).
  - After a host error the pull request's state decides: merged, it goes on and says it recovered; still open, it stops and deletes nothing [3] (proven by [5] [6]).
  - The merge commit is read again until the host gives it, never recorded empty [3] (proven by [7]).
  - An already merged pull request is not merged again; the tidy-up is finished [3] (proven by [8]).
  - When time passed, the check is run again into a new file, never over the one the person said yes to [1].
- Acceptance criteria:
  - Given a ready check and a yes, when merged, then it lands in the project's style [3] (proven by [9])
  - Given a host error after the host merged, when read again, then it is reported merged [3] (proven by [5])
  - Given a merged pull request, when run again, then nothing merges twice [3] (proven by [8])
  - Must never: a failed merge is reported as merged [3] (proven by [6])
  - Must never: a commit pushed after the check lands [3] (proven by [4])
- Example: the host times out merging #42; read again it shows merged as 9c1e4d2, and the run records 9c1e4d2 and says it recovered.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/merge-work/SKILL.md:93-110
- [2] code: garura:core/components/commands/merge-work/scripts/merge_run.py:367-394
- [3] code: garura:core/components/commands/merge-work/scripts/merge_run.py:15-26
- [4] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:470-482
- [5] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:631-641
- [6] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:642-650
- [7] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:651-657
- [8] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:658-667
- [9] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:584-600

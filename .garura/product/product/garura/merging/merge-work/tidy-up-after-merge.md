# Feature: Tidy up after the merge

Serves: bi-18   ·   Stage: confirmed - 2026-12-21

## Intent
Once the change landed, the checkout is on the pulled base, the branch is gone here and on the remote, and the issue is closed, unless that would lose work.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: bi-18.
- Out of scope: files left out; code repositories (fn-close-issue-when-all-landed, fn-clear-landed-copy).

## Expectation
- What the person sees and enters: that the branch is gone and the issue closed, or what is still left [1] [2].
- When it is refused:
  - Tidy up > no merge id
  - Tidy up > kept
  - Tidy up > still there
  - Tidy up > issue open
  - Tidy up > base not pulled
  - Tidy up > base push refused
- What the product keeps: the merge, as DATA.md names it [2].
- What it sends: the close of the issue, "Landed on <base> in <merge commit>", when the pull request did not close it [3].
- Rules:
  - The base is pulled, fast-forward only, in another worktree when it is checked out there [1] (proven by [4]).
  - A branch is deleted only when all it holds landed; one with later commits is kept and named [1] (proven by [5] [6]).
  - A fork's remote branch is left alone; the base and the default branch are never deleted [1] (proven by [7] [8]).
  - A remote that does not answer is never read as a deleted branch [1] (proven by [9]).
- Acceptance criteria:
  - Given a merge, when tidied, then the base is pulled, the branch is gone in both places and the issue closed [1] (proven by [10])
  - Given a branch that got a commit after the merge, when tidied, then it is kept and named [1] (proven by [5])
  - Given an issue the host closed, when tidied, then it is left alone [3] (proven by [11])
  - Must never: the base or the default branch is deleted [1] (proven by [8])
  - Must never: a same-named branch on the remote is deleted for a fork [1] (proven by [7])
- Example: #42 lands; main is pulled, its branch goes, #42 closes.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/merge-work/scripts/merge_run.py:27-32
- [2] code: garura:core/components/commands/merge-work/scripts/merge_run.py:395-428
- [3] code: garura:core/components/commands/merge-work/scripts/merge_run.py:244-259
- [4] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:668-679
- [5] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:512-521
- [6] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:522-530
- [7] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:546-556
- [8] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:557-565
- [9] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:539-545
- [10] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:584-600
- [11] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:625-630

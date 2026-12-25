# Feature: Check by script that the change is ready

Serves: bi-18   ·   Stage: proposed

## Intent
A script, never a judgment, lists all that stands in the way of the merge.

## Context
- Who: the product, a script [1].
- Depends on: A65.
- Read first: bi-18.
- Out of scope: fixing what it finds.

## Expectation
- What the person sees and enters: each blocker, worst first, with what to do, such as /fix-work or /build-work; each verdict that does not count, and why [2] [1].
- When it is refused:
  - Check it is ready > closed
  - Check it is ready > draft
  - Check it is ready > changes asked
  - Check it is ready > changes on the host
  - Check it is ready > no approval
  - Check it is ready > checks fail
  - Check it is ready > checks running
  - Check it is ready > conflict
  - Check it is ready > not pushed
  - Check it is ready > open task
  - Check it is ready > cannot run
- What the product keeps: the ready check, as DATA.md names it [3].
- What it sends: nothing.
- Rules:
  - Only a marked comment from someone who may write to the repository is a verdict; it counts for the commit it names, and for later commits that only add run records or merge the base [4] (proven by [5] [6]).
  - A person's approval on the host counts only for the head [4] (proven by [7]).
  - With code repositories set, only an open task of the repository that lands blocks (A65).
  - No checks at all, and no task list, block nothing [1].
- Acceptance criteria:
  - Given an approving verdict on the head and passing checks, when checked, then it is ready [1] (proven by [8])
  - Given a conflict, an open task or an unpushed commit, when checked, then each blocks [1] (proven by [9])
  - Must never: a check that could not run is read as ready [2] (proven by [10])
  - Must never: a comment that only says "verdict approved" approves [4] (proven by [11])
- Example: #42 is approved, but task 4 is open; nothing merges.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/merge-work/scripts/ready_check.py:17-43
- [2] code: garura:core/components/commands/merge-work/SKILL.md:47-64
- [3] code: garura:core/components/commands/merge-work/scripts/ready_check.py:174-176
- [4] code: garura:core/components/commands/merge-work/scripts/ready_check.py:19-24
- [5] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:413-422
- [6] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:256-269
- [7] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:437-457
- [8] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:201-206
- [9] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:239-246
- [10] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:310-338
- [11] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:404-412

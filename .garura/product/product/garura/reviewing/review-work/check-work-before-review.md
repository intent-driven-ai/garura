# Feature: Check the work is ready before anything is pushed

Serves: bi-16   ·   Stage: proposed

## Intent
Nothing leaves the machine while a change is uncommitted, a task is open or the branch holds nothing new.

## Context
- Who: a developer or a tech lead types /review-work on the issue's branch [1].
- Depends on: A65.
- Read first: the capability's rules.
- Out of scope: building an open task, which is /build-work.

## Expectation
- What the person sees and enters: the issue typed, else the number in the branch's name; "only 1,2" or their words name the part to review, else the whole task list [1] [2].
- When it is refused:
  - Review the work > no issue
  - Review the work > not clean
  - Review the work > open task
  - Review the work > unknown part
  - Review the work > no task
  - Review the work > nothing ahead
  - Review the work > on the base
- What the product keeps: the base, the merge base, the commit and the open tasks left out of the part [3].
- What it sends: nothing.
- Rules:
  - The run's own status files of the issue are not uncommitted changes [3] (proven by [4]).
  - With code repositories set, only the tasks of the repository under review count (A65).
  - A line of the task list with no task number is a note; a task line written another way is refused [3] (proven by [5]).
- Acceptance criteria:
  - Given a clean branch with every task ticked and commits ahead of its base, when checked, then it passes [3] (proven by [6])
  - Given a part named, when a task outside it is open, then it passes and lists that task as left out [3] (proven by [7])
  - Given an open task the person did not leave out, when checked, then it stops [3] (proven by [8])
  - Must never: a branch is pushed or a pull request opened while the tree is dirty [3] (proven by [9])
  - Must never: a branch with nothing ahead of its base goes up [3] (proven by [10])
- Example: on feature/42-refunds task 3 is open, so nothing is pushed and task 3 is named.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:20-24
- [2] code: garura:core/components/commands/review-work/SKILL.md:32-38
- [3] code: garura:core/components/commands/review-work/scripts/precheck.py:7-25
- [4] test: garura:core/components/commands/review-work/scripts/test_precheck.py:82-87
- [5] test: garura:core/components/commands/review-work/scripts/test_precheck.py:103-109
- [6] test: garura:core/components/commands/review-work/scripts/test_precheck.py:63-73
- [7] test: garura:core/components/commands/review-work/scripts/test_precheck.py:95-102
- [8] test: garura:core/components/commands/review-work/scripts/test_precheck.py:88-94
- [9] test: garura:core/components/commands/review-work/scripts/test_precheck.py:74-81
- [10] test: garura:core/components/commands/review-work/scripts/test_precheck.py:115-120

# Feature: Merge on this machine without touching the person's files

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
With no tracker, a merge is made with git apart from the person's files, and the base moves only when it worked, so a conflict changes nothing.

## Context
- Who: the product, for /merge-work in a local project (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-merge-checked-head.
- Out of scope: the yes and deleting the branch (C8).

## Expectation
- What the person sees and enters: the number, the style and the checked head [1].
- When it is refused:
  - Merge a pull request > the head moved
  - Merge a pull request > not open
  - Merge a pull request > it conflicts
  - Merge a pull request > nothing new
  - Merge a pull request > the base cannot move
- What the product keeps: the pull request as merged; each open local issue its body closes, closed with a comment naming the merge [2] [3].
- What it sends: the merge commit, the style used, and why it differs [2].
- Rules:
  - A squash makes one commit titled with the pull request's number, listing the branch's commits [4].
  - A rebase lands as a merge commit, with a note why: a rebase would give the reviewed commits new ids [5].
  - A base checked out in a folder moves there with its files; else only the branch moves [6].
- Acceptance criteria:
  - Given an open pull request with two commits, when it is squashed, then the base gains one commit, the issue closes and the checked-out branch stays [4] (proven by [7])
  - Given rebase, when it merges, then a merge commit lands with a note [5] (proven by [8])
  - Given a base checked out in another folder, when it merges, then that folder holds the new files and is clean [6] (proven by [9])
  - Must never: a conflict or a moved head moves the base or changes a file [1] (proven by [10])
  - Must never: one pull request merges twice [2] (proven by [7])
- Example: the clinic's pull request 1 squashes into main as "Book a visit (#1)"; issue 1 closes, naming the commit.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/local_tracker.py:24-26
- [2] code: garura:core/components/commands/_shared/local_tracker.py:390-409
- [3] code: garura:core/components/commands/_shared/local_tracker.py:57
- [4] code: garura:core/components/commands/_shared/local_tracker.py:411-437
- [5] code: garura:core/components/commands/_shared/local_tracker.py:71-76
- [6] code: garura:core/components/commands/_shared/local_tracker.py:439-451
- [7] test: garura:core/components/commands/_shared/test_tracker.py:626-641
- [8] test: garura:core/components/commands/_shared/test_tracker.py:643-649
- [9] test: garura:core/components/commands/_shared/test_tracker.py:651-657
- [10] test: garura:core/components/commands/_shared/test_tracker.py:659-671

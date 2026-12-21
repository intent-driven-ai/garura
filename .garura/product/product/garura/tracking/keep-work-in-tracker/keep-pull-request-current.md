# Feature: Keep a pull request up to date

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A command gives a pull request a new title or body, or comments on it, on any tracker, so it says what the review found.

## Context
- Who: the product, for /review-work, /fix-work and /merge-work (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-open-branch-pull-request.
- Out of scope: what the body or the comment says (C7, C8).

## Expectation
- What the person sees and enters: the number, and a title, a body or a comment [1] [2].
- When it is refused:
  - Change a pull request > no such local one
  - Reach the tracker > the host could not say or refused
- What the product keeps: the new title, body or comment on the tracker; locally, in its file, each comment with who, what and when, and the head commit as it is now [3] [4].
- What it sends: nothing beyond the tracker.
- Rules:
  - An empty title keeps the one there; a body is changed only when one is given [3] [5].
  - On GitHub the body is changed through the pull request's own issue when the owner and name are known [5].
- Acceptance criteria:
  - Given GitHub pull request 8, when its body becomes "new" and a verdict is commented, then both are on the host [5] (proven by [6])
  - Given a local pull request, when its body changes and "Verdict" is commented, then reading it gives the new body and that comment [3] (proven by [7])
  - Must never: a comment goes to a local pull request that is not there [3] (proven by [8])
  - Must never: a local comment on a pull request becomes a commit on the branch it reviews [9] (proven by [10])
- Example: /review-work posts its verdict on pull request 8; a later review updates the body with the new tasks.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:476-492
- [2] code: garura:core/components/commands/_shared/tracker.py:630-636
- [3] code: garura:core/components/commands/_shared/local_tracker.py:338-344
- [4] code: garura:core/components/commands/_shared/local_tracker.py:359-362
- [5] code: garura:core/components/commands/_shared/tracker.py:480-487
- [6] test: garura:core/components/commands/_shared/test_tracker.py:326-335
- [7] test: garura:core/components/commands/_shared/test_tracker.py:607-624
- [8] test: garura:core/components/commands/_shared/test_tracker.py:699-713
- [9] code: garura:core/components/commands/_shared/local_tracker.py:19-22
- [10] test: garura:core/components/commands/_shared/test_tracker.py:586-595

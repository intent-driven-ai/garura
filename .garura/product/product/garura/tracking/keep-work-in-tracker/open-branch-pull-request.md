# Feature: Open the one pull request of a branch

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A command opens a pull request from a branch into its base, on the host or as a local file, and a branch never has two open at once locally.

## Context
- Who: the product, for /review-work (A10) [1].
- Depends on: A10.
- Read first: bi-35; the capability's rules.
- Out of scope: the pull request's text and whether one is already open on the host (C7).

## Expectation
- What the person sees and enters: the branch, or the one checked out; the base; a title; a body; a draft or not [1].
- When it is refused:
  - Open a pull request > one open already
  - Open a pull request > no such branch
  - Open a pull request > no other base
  - Reach the tracker > the host could not say or refused
- What the product keeps: on the host, the pull request; locally, a file in the issue's folder with the branch, base, title, body, state open, draft, head commit, the time and no comments yet [2] [3].
- What it sends: its number and address [1].
- Rules:
  - A local pull request takes the number of the issue in its branch's name, else of the issue its body closes; when that number already has one, it takes the next free number [4] (fn-number-local-issues).
  - A local base must be a branch here, other than the branch itself [3].
- Acceptance criteria:
  - Given a branch on GitHub, when its pull request is opened into main, then its number and address come back [1] (proven by [5])
  - Given branch feature/1-book with an open local pull request, when another is opened for it, then it is refused [3] (proven by [6])
  - Given local branch feature/1-book, when its pull request is opened, then its number is 1 and its head is the branch's last commit [4] (proven by [6])
  - Must never: a local pull request is opened into its own branch or a base that is not here [3] (proven by [6])
  - Must never: a local pull request is opened for a branch that is not here [3] (proven by [6])
- Example: /review-work opens the clinic's local pull request 1 from feature/1-book into main.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:456-474
- [2] code: garura:core/components/commands/_shared/local_tracker.py:10-11
- [3] code: garura:core/components/commands/_shared/local_tracker.py:315-336
- [4] code: garura:core/components/commands/_shared/local_tracker.py:15-17
- [5] test: garura:core/components/commands/_shared/test_tracker.py:326-335
- [6] test: garura:core/components/commands/_shared/test_tracker.py:607-624

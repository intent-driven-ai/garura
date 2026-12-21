# Feature: Keep an issue up to date as the work moves

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A command comments on an issue, replaces its body or closes it, on any tracker, so the issue says where its work stands.

## Context
- Who: the product, for a developer's command, such as /shape-work, /merge-work or /learn-work (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-read-issues.
- Out of scope: what the comment says (each command); a plan item's status (R68).

## Expectation
- What the person sees and enters: the issue's number and a comment, a new body, or a close with an optional comment and a reason, completed or not planned [1] [2].
- When it is refused:
  - Change an issue > no such local issue
  - Change an issue > its body on GitHub with no owner and name
  - Reach the tracker > the host could not say or refused
- What the product keeps: the comment, the body or the closed state on the tracker; locally, comments in their own file, oldest first, each with its time and the name in the machine's git settings [3] [4].
- What it sends: nothing beyond the tracker.
- Rules:
  - On GitHub a close records its reason; GitLab and the local files keep only that it closed [2] [5].
  - On GitLab the closing comment is added first, then the issue closes [2].
  - A local comment keeps its words exactly, also words that look like the start of another comment [6].
- Acceptance criteria:
  - Given a GitHub issue, when it is closed as not planned with no comment, then the host records not planned [2] (proven by [7])
  - Given a local issue, when it is closed with "Landed.", then it reads closed and "Landed." is its comment [5] (proven by [8])
  - Given a local comment that holds a line like a new comment's mark, when the comments are read, then it is one comment, as written [6] (proven by [9])
  - Must never: a comment goes to a local issue that is not there [1] (proven by [8])
  - Must never: a refusal of the host reads as done [3] (proven by [10])
- Example: /merge-work closes issue 12 with "Landed in abc." on GitHub, as completed.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:420-438
- [2] code: garura:core/components/commands/_shared/tracker.py:440-453
- [3] code: garura:core/components/commands/_shared/tracker.py:226-230
- [4] code: garura:core/components/commands/_shared/local_tracker.py:255-261
- [5] code: garura:core/components/commands/_shared/local_tracker.py:266-270
- [6] code: garura:core/components/commands/_shared/local_tracker.py:227-235
- [7] test: garura:core/components/commands/_shared/test_tracker.py:186-192
- [8] test: garura:core/components/commands/_shared/test_tracker.py:560-574
- [9] test: garura:core/components/commands/_shared/test_tracker.py:576-584
- [10] test: garura:core/components/commands/_shared/test_tracker.py:198-201

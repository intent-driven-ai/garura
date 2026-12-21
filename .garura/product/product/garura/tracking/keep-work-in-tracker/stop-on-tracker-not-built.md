# Feature: Stop plainly on a tracker that is not built yet

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A project that names Jira, ADO or Linear is told in one plain line that the tracker is not built yet and what to set instead, and nothing is read or written.

## Context
- Who: the product, when a command reaches the tracker; a developer reads the line (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-choose-where-work-is-kept.
- Out of scope: working with these trackers (R67).

## Expectation
- What the person sees and enters: the one line, naming the tracker and the three values that work [2].
- When it is refused:
  - Reach the tracker > a tracker not built yet
- What the product keeps: nothing [1].
- What it sends: nothing; no host is called [1].
- Rules:
  - The settings accept jira, ado and linear; every call of the client on them stops with the same line [2] [3].
- Acceptance criteria:
  - Given the tracker jira, when a command reads an issue, then it stops with the line of its Actions row, naming jira [2] (proven by [4])
  - Given the tracker ado or linear, when a command reads an issue, then it stops with the same line, naming that tracker [2] (proven by [4])
  - Must never: a call of the client reaches a host while the tracker is not built [1] (proven by [4])
  - Must never: a tracker not built is read as local or as a host [1] (proven by [5])
- Example: a team writes linear; /shape-work stops at its first read of the tracker with the line, and the team sets gitlab.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:193-204
- [2] code: garura:core/components/commands/_shared/settings.py:78-83
- [3] code: garura:core/config.yaml:13
- [4] test: garura:core/components/commands/_shared/test_tracker.py:129-135
- [5] test: garura:core/components/commands/_shared/test_tracker.py:93-96

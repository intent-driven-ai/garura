# Feature: Open an issue with its kind

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A command opens a new issue and marks its kind, Bug, Task or Feature, as well as the tracker allows.

## Context
- Who: the product, for /shape-work or /fix-work (A10) [1].
- Depends on: A10; Q24.
- Read first: bi-35; the capability's rules.
- Out of scope: whether the issue is needed (C4, C6); a parent for the issue (R71).

## Expectation
- What the person sees and enters: a title, a body, a kind and labels; an empty label is left out [1] [2].
- When it is refused:
  - Reach the tracker > the host could not say or refused
- What the product keeps: the issue; locally, as a file (DATA.md, An issue on the tracker) [3].
- What it sends: on GitHub the issue is given to the account that runs the command [2].
- Rules:
  - On GitHub the kind goes in the issue's type field; where the repository has no types, it becomes a label in small letters instead (Q24) [4].
  - On GitLab the kind is always a label [5].
  - Locally the kind is kept as the type [3].
- Acceptance criteria:
  - Given a GitHub repository with types, when a Bug is opened, then its type is Bug and its labels are those given [4] (proven by [7])
  - Given a GitHub repository with no types, when a Task is opened, then it carries the label task and no type [4] (proven by [8])
  - Given GitLab, when a Bug is opened, then it carries the label bug [5] (proven by [9])
  - Given a local project, when a Bug is opened, then its file holds the type and the body as given [3] (proven by [10])
  - Must never: a kind is lost because the host has no type field [4] (proven by [8])
  - Must never: the kind's label is added when the issue already carries it [4] (not proven by a test)
- Example: /fix-work files "Booked twice" in a project with no tracker; it is local issue 2, type Bug.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:375-402
- [2] code: garura:core/components/commands/_shared/tracker.py:381-386
- [3] code: garura:core/components/commands/_shared/local_tracker.py:7-8
- [4] code: garura:core/components/commands/_shared/tracker.py:404-418
- [5] code: garura:core/components/commands/_shared/tracker.py:387-392
- [6] code: garura:core/components/commands/_shared/local_tracker.py:248-253
- [7] test: garura:core/components/commands/_shared/test_tracker.py:156-161
- [8] test: garura:core/components/commands/_shared/test_tracker.py:163-168
- [9] test: garura:core/components/commands/_shared/test_tracker.py:170-184
- [10] test: garura:core/components/commands/_shared/test_tracker.py:533-543

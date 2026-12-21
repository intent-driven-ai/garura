# Feature: Read the tracker an older settings file names

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A project whose settings still use an older way to name its tracker keeps working, and one that says none is told how to change it.

## Context
- Who: the product, when a command reads the settings; a developer reads the line (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-choose-where-work-is-kept.
- Out of scope: how an install changes the settings (C12).

## Expectation
- What the person sees and enters: nothing; with none, a line in each answer of the client [2] [3].
- When it is refused:
  - Choose where work is kept > a tracker it does not know
- What the product keeps: nothing; the settings are read as they are [1].
- What it sends: nothing.
- Rules:
  - With no tracker set, the tracker an older file names for its issues is used, else the code host it names [1].
  - "none", a value that is gone, is read as local [1] [2].
- Acceptance criteria:
  - Given only an older code host of github, when the settings are read, then the work is on GitHub [1] (proven by [4])
  - Given an older code host of github and older issues kept locally, when they are read, then the work is local [1] (proven by [4])
  - Given "none", when a command lists issues, then they are read as local, with the line to run the install [2] (proven by [5])
  - Must never: an older key wins over the tracker set today [1] (proven by [4])
  - Must never: "none" is run as a value of its own [1] (proven by [5])
- Example: a project set up a year ago still names its code host the older way; /view-work lists its issues from GitHub.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/settings.py:91-109
- [2] code: garura:core/components/commands/_shared/settings.py:79
- [3] code: garura:core/components/commands/_shared/tracker.py:797-798
- [4] test: garura:core/components/commands/_shared/test_tracker.py:107-111
- [5] test: garura:core/components/commands/_shared/test_tracker.py:116-123

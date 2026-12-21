# Feature: Choose where issues and pull requests are kept

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A team says once, in one setting, whether its issues and pull requests live on GitHub, on GitLab or as files in the project, and nothing guesses it.

## Context
- Who: a team lead, who edits the project's settings of Garura; no sign-in (A9) [1].
- Depends on: A9.
- Read first: bi-35; the capability's rules.
- Out of scope: Jira, ADO and Linear (fn-stop-on-tracker-not-built); an older settings file (fn-read-older-tracker-setting); the host the install first writes (C12).

## Expectation
- What the person sees and enters: local, github, gitlab, jira, ado or linear; for GitHub or GitLab, the owner, the name and, for GitLab, the host, in that host's own block [1] [2].
- When it is refused:
  - Choose where work is kept > a tracker it does not know
- What the product keeps: the tracker and the host's details, in the project's settings of Garura [1].
- What it sends: nothing.
- Rules:
  - With nothing set, or no settings at all, the work is local [3] [4].
  - The git remote never chooses it [3].
  - The host's address is the one given, else made from the host, the owner and the name; a GitLab owner may be a nested group [2] [5].
- Acceptance criteria:
  - Given no tracker set and a git remote on GitHub, when a command reads the settings, then the work is local [3] (proven by [6] [7])
  - Given gitlab with a host and a nested group, when the settings are read, then the address is made from them [5] (proven by [8])
  - Given "trello", when the settings are read, then it stops and names the allowed values [4] (proven by [9])
  - Must never: the git remote decides where the work is kept [3] (proven by [10])
  - Must never: a tracker Garura does not know is run as a default [4] (proven by [9])
- Example: a clinic's team with no tracker leaves the setting empty; /shape-work opens issue 1 as a file in the project.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:8-21
- [2] code: garura:core/config.yaml:23-28
- [3] code: garura:core/components/commands/_shared/tracker.py:9-14
- [4] code: garura:core/components/commands/_shared/settings.py:99-113
- [5] code: garura:core/components/commands/_shared/tracker.py:154-158
- [6] test: garura:core/components/commands/_shared/test_tracker.py:89-91
- [7] test: garura:core/components/commands/_shared/test_tracker.py:513-522
- [8] test: garura:core/components/commands/_shared/test_tracker.py:66-70
- [9] test: garura:core/components/commands/_shared/test_tracker.py:98-101
- [10] test: garura:core/components/commands/_shared/test_tracker.py:113-114

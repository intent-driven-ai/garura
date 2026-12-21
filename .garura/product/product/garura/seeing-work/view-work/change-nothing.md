# Feature: Change nothing while showing the work

Serves: bi-25   ·   Stage: confirmed - 2026-12-21

## Intent
A run of the view leaves every file, the git state and the tracker as they were, and points to the command that would change them.

## Context
- Who: anyone on the team, and the product [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: putting right what the view shows, which the command it names does.

## Expectation
- What the person sees and enters: the view; the command to type for anything that needs changing [2].
- When it is refused: nothing is refused.
- What the product keeps: nothing [1].
- What it sends: nothing; the tracker is only read [3].
- Rules:
  - No file is opened for writing; git is only read, by show, ls-tree, rev-list, for-each-ref and branch --show-current [3] (proven by [4]).
  - The tracker is read by view-issue, list-issues, view-pr and find-prs alone [3] (proven by [4]).
  - The command never runs the command the view names; the person types it [5].
  - The command never reads the hidden eval [6].
- Acceptance criteria:
  - Given an issue with a plan, a run record and a status, when the view of one issue, the view of all open work and the machine-readable view are printed, then the files are as they were [3] (proven by [4])
  - Given those three runs, when the tracker's calls are listed, then each is a read [3] (proven by [4])
  - Must never: a file, a commit or a branch changes during the run [1] [3] (proven by [4])
  - Must never: anything is written to the tracker [1] [3] (proven by [4])
- Example: Ravi types /view-work on #42 and sees /merge-work next; nothing is reviewed or merged until he types it.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/view-work/reference/ice.md:9
- [2] code: garura:core/components/commands/view-work/SKILL.md:70-71
- [3] code: garura:core/components/commands/view-work/scripts/view.py:28-30
- [4] test: garura:core/components/commands/view-work/scripts/test_view.py:444-459
- [5] code: garura:core/components/commands/view-work/SKILL.md:72
- [6] code: garura:core/components/commands/view-work/SKILL.md:73

# Feature: Lay the two side panels beside the commands

Recommended: R80, from a document

Serves: bi-26   ·   Stage: proposed

## Intent
A project that installs or upgrades Garura has both side panels ready to open, and no command changes for them [1].

## Context
- Who: the product, for the person who installs or upgrades [1].
- Depends on: A23.
- Read first: the capability's rules; Open the panel on the issue a session works on; Open the panel on all of a project's work.
- Out of scope: what the panels show.

## Expectation
- What the person sees and enters: nothing to enter; a line for the panels, as for each kind of part laid [2].
- When it is refused: nothing is refused.
- What the product keeps: each panel, in the install record [3].
- What it sends: nothing.
- Rules:
  - The panels are laid beside the commands, and Garura's commands do not know they exist [1].
  - A panel is laid, laid again by an upgrade and taken out by an uninstall like any other part on the record; a project whose coding tool cannot show them gets none [3] [4] [6] [1].
  - The way of running a project's work is laid with the orchestrator panel, so it holds in every project from the first day [9].
  - An uninstall leaves the orchestrator's list and notes, which stand outside the project [5] [4].
- Acceptance criteria:
  - Given a project whose coding tool can show the panels, when Garura is installed, then both commands can be typed there [1]
  - Given a project with a Garura from before the panels, when it is upgraded, then both panels are there [6]
  - Given both panels on the record, when Garura is uninstalled, then both are gone [4]
  - Must never: a command is changed so that a panel works [1] [7]
  - Must never: an install opens a panel [8]
- Example: Ravi upgrades the clinic's project. Both panels are listed among the parts laid, and nothing opens before he types /view-executor.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: view-executor-definition-and-design.md:286-287
- [2] code: garura:core/components/plays/install-garura/SKILL.md:37-45
- [3] code: garura:core/components/plays/install-garura/SKILL.md:72-75
- [4] code: garura:core/components/plays/uninstall-garura/SKILL.md:20-25
- [5] document: view-executor-definition-and-design.md:533-534
- [6] code: garura:core/components/plays/install-garura/SKILL.md:163
- [7] document: view-executor-definition-and-design.md:27
- [8] document: view-executor-definition-and-design.md:25
- [9] person: statement-2026-12-24-review.md:1

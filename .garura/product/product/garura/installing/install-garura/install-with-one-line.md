# Feature: Install Garura with one line in the project's folder

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
A person in the project's folder runs one line that downloads the version named and lays Garura there, with no copy of Garura's source.

## Context
- Who: a person at a terminal in the project's folder.
- Depends on: A3.
- Read first: the capability's rules.
- Out of scope: installing from a clone.

## Expectation
- What the person sees and enters: a version or none, a release tag or main for the newest work; a project name or none, then the folder's name [1] [2]. They see the version, each step, what was laid and the next steps [3].
- When it is refused:
  - Install with one line > the version does not exist
  - Install with one line > no latest release
  - Install with one line > a word it does not know
  - Install with one line > a flag with no value
- What the product keeps: the installed version, for main with the start of its commit; the install record; the settings, named for the project [4].
- What it sends: nothing.
- Rules:
  - A project that already has Garura's settings is upgraded instead [5].
  - The project's instructions become its instructions file, or go beside the one it has [6].
  - Today the person runs the line themselves; the person decided it starts from a prompt in their coding agent [11].
- Acceptance criteria:
  - Given an empty project, when the person runs the line with main, then the commands and the context tool are laid and the version reads main with its commit [4] (proven by [7])
  - Given a project with no instructions file, when Garura is installed, then the project gets Garura's instructions [6] (proven by [8])
  - Must never: a version that does not exist installs the newest work instead [2] [9] (not proven by a test)
  - Must never: the admin tools are laid in the project [10] (proven by [7])
- Example: Priya runs the line in her shop's folder with main; it ends "Garura main@01234567 initialized successfully!".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:installer/install.sh:40-68
- [2] document: garura:README.md:187-190
- [3] code: garura:installer/install.sh:507-525
- [4] code: garura:installer/install.sh:92-100
- [5] code: garura:installer/install.sh:72-77
- [6] code: garura:installer/install.sh:216-243
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:1553-1567
- [8] test: garura:core/components/plays/install-garura/scripts/test_install.py:1649-1652
- [9] code: garura:installer/install.sh:107-111
- [10] code: garura:installer/install.sh:461-462
- [11] person: statement-2026-12-17-c12.md:1

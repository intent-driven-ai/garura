# Feature: Take out only the parts the install record names

Serves: bi-28   ·   Stage: confirmed - 2026-12-21

## Intent
The person takes Garura out, and exactly what the install record names goes.

## Context
- Who: a person leaving Garura, in a clone of Garura, naming the project's folder [1] [2].
- Depends on: A4.
- Read first: the capability's rules.
- Out of scope: the context tool (fn-remove-context-tool-and-guide); the person's own parts (fn-put-back-persons-parts).

## Expectation
- What the person sees and enters: the project's folder; the run ends with "done — removed <n> item(s)" [3] [4].
- When it is refused:
  - Uninstall > the folder is not there
  - Uninstall > the record cannot be read
  - Uninstall > there is no record
- What the product keeps: nothing; the install record is removed last [5].
- What it sends: nothing.
- Rules:
  - What goes, when the record names it: commands, skills, agents, shared files, Garura's settings, its instructions written beside the project's own, the installed version, the ignore rules, each tool and the tools' ignore file [6] [7] [8].
  - A public install's record is reversed the same way [11] (proven by [12]).
- Acceptance criteria:
  - Given an install, when the person uninstalls, then each command, the tools and Garura's empty folders are gone [6] (proven by [13])
  - Given a tool a re-install recorded, when the person uninstalls, then the tool and the tools' ignore file are gone [7] (proven by [14])
  - Given no install record, when the person uninstalls, then nothing changes and the run says there is nothing to do [3] (not proven by a test)
  - Must never: a file or folder outside the project's folder is removed, even when the record names it [9] (proven by [10])
  - Must never: the project's own instructions file is removed [8] (proven by [12])
- Example: Ana uninstalls Garura from the shop's project; the commands and tools go, the run counts them, and her instructions file is as she wrote it.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/uninstall-garura/SKILL.md:9-12
- [2] code: garura:core/components/plays/uninstall-garura/SKILL.md:69-70
- [3] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:135-139
- [4] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:246-249
- [5] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:207-208
- [6] code: garura:core/components/plays/uninstall-garura/SKILL.md:41-59
- [7] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:183-197
- [8] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:161-165
- [9] code: garura:core/components/plays/install-garura/scripts/persons_files.py:56-60
- [10] test: garura:core/components/plays/install-garura/scripts/test_install.py:847-859
- [11] code: garura:core/components/plays/install-garura/scripts/persons_files.py:177-183
- [12] test: garura:core/components/plays/install-garura/scripts/test_install.py:1624-1647
- [13] test: garura:core/components/plays/install-garura/scripts/test_install.py:901-905
- [14] test: garura:core/components/plays/install-garura/scripts/test_install.py:1286-1308

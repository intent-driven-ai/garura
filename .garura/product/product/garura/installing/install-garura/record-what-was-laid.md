# Feature: Record what the install laid

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
The install keeps one record of each part, tool and file it laid, of what it kept and retired, so uninstall reverses exactly that and the next install knows its own parts.

## Context
- Who: the product, for the person who installs and for uninstall [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: taking Garura out, which uninstall does.

## Expectation
- What the person sees and enters: nothing to enter.
- When it is refused: nothing is refused.
- What the product keeps: the install record; the public installer also keeps the installed version [1] [2].
- What it sends: nothing.
- Rules:
  - The record names the kind of each part, because commands and skills share one folder [1].
  - A part the person had is noted in the record at once, so an install that stops part way still gives it back [3].
  - The public installer keeps on the record a part an earlier install laid that is still in the project [4].
  - Only the public installer writes the installed version; the admin tool's record holds none [2] [5].
  - A review leaves out a file only when the record lists it, and never the project's own files [6] (proven by [7]).
- Acceptance criteria:
  - Given a public install of main, when it ends, then the version reads main with its commit [2] (proven by [8])
  - Given a record that lists a skill, a tool and the guide, when a file is looked up, then each counts as Garura's [6] (proven by [7])
  - Given an update that took a part away, when the earlier commit's record is read, then the part still counts as Garura's [6] (proven by [9])
  - Must never: the project's instructions or settings count as Garura's install [6] (proven by [7])
  - Must never: a record entry outside Garura's folders hides the product's code [6] (proven by [10])
- Example: Ravi reviews his branch after an upgrade; the files the record lists are left out, and his own code is reviewed.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/SKILL.md:72-75
- [2] code: garura:installer/install.sh:501-504
- [3] code: garura:core/components/plays/install-garura/scripts/persons_files.py:163-166
- [4] code: garura:core/components/plays/install-garura/scripts/persons_files.py:172
- [5] code: garura:core/components/plays/install-garura/scripts/install.py:445-452
- [6] code: garura:core/components/commands/_shared/garura_install.py:2-12
- [7] test: garura:core/components/commands/_shared/test_garura_install.py:33-41
- [8] test: garura:core/components/plays/install-garura/scripts/test_install.py:1553-1567
- [9] test: garura:core/components/commands/_shared/test_garura_install.py:47-54
- [10] test: garura:core/components/commands/_shared/test_garura_install.py:42-46

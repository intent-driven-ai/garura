# Feature: Lay the commands, skills and agents where the coding tool finds them

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
Each command, skill and agent of the version lands whole where the coding tool finds it, and nothing marked stale lands.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: what the person had in those places (fn-keep-persons-own-parts).

## Expectation
- What the person sees and enters: nothing to enter; a line for each kind of part laid [1].
- When it is refused: nothing is refused.
- What the product keeps: each part laid, in the install record with its kind [2].
- What it sends: nothing.
- Rules:
  - A command is laid like a skill, with its intent file and scripts, and keeps its own model; a skill keeps none, so it runs on its user's; an agent keeps its own [1] (proven by [3] [4]).
  - The files they share are laid in one shared folder [1].
  - A part whose page says deprecated or stale is not laid; the admin tool takes out one that became stale [5] (proven by [6] [7]).
  - A folder with no page, or named from a dot or an underscore, is skipped [8].
- Acceptance criteria:
  - Given a command of the version, when Garura is installed, then its page, intent file and scripts are laid together [1] (proven by [3])
  - Given a command marked stale, when Garura is installed, then it is not laid [5] (proven by [6])
  - Given a part that became stale, when the admin tool installs again, then it is taken out [5] (proven by [7])
  - Must never: the install or uninstall admin tool is laid [9] (proven by [10])
  - Must never: a skill keeps a model of its own [1] (proven by [4])
- Example: the version holds /build-work and an old command marked stale; after the install only /build-work is there, with its scripts.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/SKILL.md:37-45
- [2] code: garura:core/components/plays/install-garura/SKILL.md:72-75
- [3] test: garura:core/components/plays/install-garura/scripts/test_install.py:183-196
- [4] test: garura:core/components/plays/install-garura/scripts/test_install.py:197-206
- [5] code: garura:installer/install.sh:387-389
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:1079-1089
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:1098-1110
- [8] code: garura:core/components/plays/install-garura/SKILL.md:127-128
- [9] code: garura:core/components/plays/install-garura/SKILL.md:53
- [10] test: garura:core/components/plays/install-garura/scripts/test_install.py:207-213

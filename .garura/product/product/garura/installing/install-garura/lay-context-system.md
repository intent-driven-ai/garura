# Feature: Lay the context tool and its guide, with no practice pages

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
The install lays the context tool with its settings, the project's empty context folder, short-term context's folder and the guide every agent reads, and no practice page.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: Phoenix context itself, which the tool downloads on first need [2].

## Expectation
- What the person sees and enters: a line for the tool, whether its settings were kept or written, and the guide [3].
- When it is refused: nothing is refused.
- What the product keeps: the context tool's settings [1].
- What it sends: nothing.
- Rules:
  - A re-install replaces the tool whole and keeps settings a person edited; an older default place or address becomes today's [4] (proven by [5] [6]).
  - The new copy is made whole before it replaces the old one [7] (proven by [8]).
  - The memory tool and guide of an older install are removed when its record lists them; a rules file a person wrote under that name stays, but see D18 [9] (proven by [10] [11]). The project's file of usage numbers that an older install kept is removed too [16] (proven by [17]).
  - Nothing is laid on the machine, and a folder an older install laid there stays, unread [12] (proven by [13]).
- Acceptance criteria:
  - Given a project, when Garura is installed, then the tool, its settings and the guide are laid [1] (proven by [14])
  - Given settings a person edited, when Garura is installed again, then their values stay [4] (proven by [5] [15])
  - Given a re-install that stops part way, when it stops, then the old tool and settings are where they were [7] (proven by [8])
  - Must never: a practice page is written on the machine [12] (proven by [13])
  - Must never: the admin tool removes a rules file no earlier record lists [9] (proven by [11])
- Example: Ana edited where the tool reads Phoenix context from; after the upgrade her value stays and the tool is new.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/SKILL.md:89-99
- [2] code: garura:core/components/plays/install-garura/SKILL.md:113-115
- [3] code: garura:core/components/plays/install-garura/scripts/context_system.py:245-262
- [4] code: garura:core/components/plays/install-garura/SKILL.md:98-104
- [5] test: garura:core/components/plays/install-garura/scripts/test_install.py:478-489
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:687-710
- [7] code: garura:core/components/plays/install-garura/scripts/context_system.py:218-233
- [8] test: garura:core/components/plays/install-garura/scripts/test_install.py:490-502
- [9] code: garura:core/components/plays/install-garura/scripts/context_system.py:180-203
- [10] test: garura:core/components/plays/install-garura/scripts/test_install.py:516-527
- [11] test: garura:core/components/plays/install-garura/scripts/test_install.py:528-532
- [12] code: garura:core/components/plays/install-garura/SKILL.md:126-128
- [13] test: garura:core/components/plays/install-garura/scripts/test_install.py:376-389
- [14] test: garura:core/components/plays/install-garura/scripts/test_install.py:392-416
- [15] test: garura:core/components/plays/install-garura/scripts/test_install.py:1693-1705
- [16] code: garura:core/components/plays/install-garura/scripts/context_system.py:242-245
- [17] test: garura:core/components/plays/install-garura/scripts/test_install.py:735-749

# Feature: Install Garura from a clone with the admin tool

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
A person who builds Garura lays the clone they work in into a project's folder with the admin tool, which finds the clone by itself.

## Context
- Who: a person who builds Garura, at a terminal in the clone [1].
- Depends on: A3.
- Read first: the capability's rules.
- Out of scope: the public download; choosing a set of parts (R38).

## Expectation
- What the person sees and enters: the project's folder, made when absent; the coding tool, by default the one supported; the clone, when the script is not inside it; whether to write the settings new; where Phoenix context lives and comes from [2]. The project's name is its folder's name [3]. The run ends with how many parts it laid and retired [4].
- When it is refused:
  - Install from a clone > the other coding tool
  - Install from a clone > the clone is no Garura
- What the product keeps: the install record and the settings; no installed version (R44) [5].
- What it sends: nothing.
- Rules:
  - The clone is found by going up from the script to the folder that holds Garura's parts and settings [6].
  - There is one set of parts, every command, skill and agent [7] (proven by [8]).
  - Today the person runs the admin tool themselves; the person decided it starts from a prompt in their coding agent [13].
- Acceptance criteria:
  - Given a clone, when the person installs into a new folder, then the folder is made and each command is laid with its intent file and scripts [2] (proven by [9])
  - Given the other coding tool, when the person installs, then the run stops and no folder is made [10] (proven by [11])
  - Must never: an install for the other coding tool changes the project [10] (proven by [12])
  - Must never: a smaller set of parts is laid [7] (proven by [8])
- Example: Ravi runs the admin tool from his clone with the shop's folder; it ends saying how many agents, commands and skills it laid.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/SKILL.md:9-17
- [2] code: garura:core/components/plays/install-garura/SKILL.md:143-158
- [3] code: garura:core/components/plays/install-garura/scripts/install.py:310
- [4] code: garura:core/components/plays/install-garura/scripts/install.py:503-504
- [5] code: garura:core/components/plays/install-garura/scripts/install.py:445-452
- [6] code: garura:core/components/plays/install-garura/scripts/install.py:115-140
- [7] code: garura:core/components/plays/install-garura/SKILL.md:160-161
- [8] test: garura:core/components/plays/install-garura/scripts/test_install.py:224-230
- [9] test: garura:core/components/plays/install-garura/scripts/test_install.py:183-196
- [10] code: garura:core/components/plays/install-garura/scripts/install.py:87-98
- [11] test: garura:core/components/plays/install-garura/scripts/test_install.py:472-477
- [12] test: garura:core/components/plays/install-garura/scripts/test_install.py:459-471
- [13] person: statement-2026-12-17-c12.md:1

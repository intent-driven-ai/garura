# Feature: Bring a copy of Phoenix context on the machine up to its source

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
When a copy of Phoenix context is already on the machine, the install's check first brings it up to its source, so this version's commands find the pages they need.

## Context
- Who: the product, for the person who installs [1].
- Depends on: Q15.
- Read first: the capability's rules.
- Out of scope: the first download, which the first command that needs a page makes [2].

## Expectation
- What the person sees and enters: nothing of its own; the check then names the version on the machine [3].
- When it is refused: nothing is refused.
- What the product keeps: the copy on the machine, brought up to date [1].
- What it sends: nothing.
- Rules:
  - Nothing is downloaded when no copy is on the machine [2] (proven by [4]).
  - A copy that cannot be brought up to date is left as it is, and the check goes on [1].
  - The admin tool's own words say the install never writes to Phoenix context's place; the code brings a copy there up to date (Q15) [5] [1].
- Acceptance criteria:
  - Given an older copy on the machine, when Garura is installed, then it is brought up to its source before the pages are checked [1] (not proven by a test)
  - Given no copy, when Garura is installed, then none is downloaded [2] (proven by [4])
  - Must never: the install lays a practice page of its own on the machine [6] (proven by [4])
  - Must never: the check fails because the copy could not be brought up to date [1] (not proven by a test)
- Example: Ravi's machine holds last month's Phoenix context; the install brings it up to date, and the check names the new version.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/scripts/context_system.py:337-342
- [2] code: garura:core/components/plays/install-garura/scripts/context_system.py:299
- [3] code: garura:core/components/plays/install-garura/scripts/context_system.py:413-414
- [4] test: garura:core/components/plays/install-garura/scripts/test_install.py:1553-1567
- [5] code: garura:core/components/plays/install-garura/SKILL.md:191-192
- [6] code: garura:core/components/plays/install-garura/SKILL.md:113-115

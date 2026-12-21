# Feature: Keep the person's own instructions, agents and skills beside Garura's

Serves: bi-26, bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
What the person had where Garura lays a part, and their instructions file, is kept beside it, said aloud, and put back by uninstall.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: a person's edit to a part Garura laid (R42).

## Expectation
- What the person sees and enters: for each part kept, "KEPT YOURS: <part> was there already. It is now <part>.before-garura, and uninstall puts it back." [2]
- When it is refused: nothing is refused.
- What the product keeps: each part the person had and where it is kept, in the install record [2].
- What it sends: nothing.
- Rules:
  - A part is the person's when no earlier install record lists it; a kept skill's page is renamed too, so the coding tool loads one skill of that name [1].
  - A part the same, byte for byte, as Garura's was Garura's, and nothing is kept [3] (proven by [4]).
  - Garura's instructions go beside an instructions file the project has, and always beside on an upgrade [5] [6] (proven by [7]).
  - The instructions laid are the project's rules for working with Garura, never Garura's development guide [8] (proven by [9]).
  - When Garura no longer lays a part at a kept place, the person's goes back [10] (proven by [11]).
- Acceptance criteria:
  - Given the person's instructions file, agent and skill, when Garura is installed and upgraded, then all three are as they were, each kept once [1] [5] (proven by [7])
  - Given that project, when Garura is uninstalled, then each is back in its place [1] (proven by [7])
  - Must never: the project's own instructions file is changed [5] (proven by [7])
  - Must never: a part the same as Garura's is kept as the person's [3] (proven by [4])
- Example: Ana has her own code-builder agent; after the install it sits beside Garura's, and the run says KEPT YOURS.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/SKILL.md:47-51
- [2] code: garura:core/components/plays/install-garura/scripts/persons_files.py:118-128
- [3] code: garura:core/components/plays/install-garura/scripts/persons_files.py:4-7
- [4] test: garura:core/components/plays/install-garura/scripts/test_install.py:801-806
- [5] code: garura:core/components/plays/install-garura/SKILL.md:185-189
- [6] code: garura:installer/install.sh:216-221
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:1624-1647
- [8] code: garura:core/components/plays/install-garura/scripts/install.py:336-342
- [9] test: garura:core/components/plays/install-garura/scripts/test_install.py:162-169
- [10] code: garura:core/components/plays/install-garura/scripts/install.py:486-489
- [11] test: garura:core/components/plays/install-garura/scripts/test_install.py:807-815

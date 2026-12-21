# Feature: Give the person back what the install kept beside

Serves: bi-28   ·   Stage: confirmed - 2026-12-21

## Intent
What of the person's own the install moved aside goes back to its place, unless something else stands there now.

## Context
- Who: the product, for the person who uninstalls [1].
- Depends on: none.
- Read first: fn-keep-persons-own-parts.
- Out of scope: the project's own instructions file, which the install never moves.

## Expectation
- What the person sees and enters: "put back your own <part>" for each part, or "would put back" in a dry run [2].
- When it is refused:
  - Put back what the person had > something else is in its place
  - Put back what the person had > its place is outside the project
- What the product keeps: nothing [3].
- What it sends: nothing.
- Rules:
  - A kept skill's page gets its own name back, so the coding tool loads it again [4] (proven by [5]).
  - A part kept under an old name of Garura's goes back under that name [6].
  - A part the person had where a later install retired Garura's is already back, and stays as it is [7].
  - Only what the record lists as kept goes back [2].
- Acceptance criteria:
  - Given the person's agent, skill, shared page and ignore file, when Garura is installed twice and uninstalled, then each is as they left it, with no kept copy [1] (proven by [5])
  - Given a skill of the person's under an old Garura name, when Garura is uninstalled, then it reads as before [2] [4] (proven by [6])
  - Given a public install over the person's agent and skill, when Garura is uninstalled, then each is in its place [3] (proven by [8])
  - Must never: something standing in the part's place by now is replaced by the kept part [2]
  - Must never: a kept part is moved to a place outside the project [2] [9]
- Example: Ana's own code-builder agent is back in its place after the uninstall.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/uninstall-garura/SKILL.md:37-39
- [2] code: garura:core/components/plays/install-garura/scripts/persons_files.py:131-147
- [3] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:204-205
- [4] code: garura:core/components/plays/install-garura/scripts/persons_files.py:63-67
- [5] test: garura:core/components/plays/install-garura/scripts/test_install.py:769-786
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:824-831
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:807-814
- [8] test: garura:core/components/plays/install-garura/scripts/test_install.py:1624-1647
- [9] code: garura:core/components/plays/install-garura/scripts/persons_files.py:56-60

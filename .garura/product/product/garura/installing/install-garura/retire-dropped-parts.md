# Feature: Take out the parts the version dropped or renamed

Serves: bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
The admin tool takes out each part the last install recorded that this version no longer lays, and each part laid under an old name, and nothing else.

## Context
- Who: the product, for the person who installs from a clone [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the public installer, which takes nothing out (R44) [2].

## Expectation
- What the person sees and enters: "retired: <part> (placed by a previous install, no longer in source)", or "(old name; now <part>)" [1] [3].
- When it is refused:
  - Take out dropped parts > a place outside the project
- What the product keeps: the retired parts, in the install record [4].
- What it sends: nothing.
- Rules:
  - Only parts the last record lists are taken out, and only inside the project [1].
  - A part under an old name goes only when its page still carries that name; one no record lists is kept beside as the person's [3] (proven by [5] [6]).
  - The public installer keeps a part that left the version where it is, and on the record [2].
  - A place Garura no longer needs goes back to the person who had it [7] (proven by [8]).
- Acceptance criteria:
  - Given a play an earlier install laid and recorded, when Garura is installed again, then it is retired [1] (proven by [9])
  - Given a part under its old name, when Garura is installed, then it goes and the project's own folders stay [3] (proven by [5])
  - Must never: a part no record lists is deleted [1] [3] (proven by [6])
  - Must never: a place outside the project is touched [1] (not proven by a test)
- Example: the last install laid an old play the version dropped; the upgrade from Ravi's clone says "retired" and the play is gone.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/scripts/install.py:365-396
- [2] code: garura:core/components/plays/install-garura/scripts/persons_files.py:172
- [3] code: garura:core/components/plays/install-garura/scripts/install.py:399-442
- [4] code: garura:core/components/plays/install-garura/scripts/install.py:481-484
- [5] test: garura:core/components/plays/install-garura/scripts/test_install.py:997-1013
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:824-832
- [7] code: garura:core/components/plays/install-garura/scripts/install.py:486-489
- [8] test: garura:core/components/plays/install-garura/scripts/test_install.py:807-815
- [9] test: garura:core/components/plays/install-garura/scripts/test_install.py:1014-1023

# Feature: Reverse a record an older install wrote

Serves: bi-28   ·   Stage: confirmed - 2026-12-21

## Intent
A project installed by an older Garura, whose record names its parts by name only or calls context "memory", is taken out as completely as one installed today.

## Context
- Who: the product, for the person who uninstalls [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the pages an older install laid on the machine, which stay (fn-keep-team-work).

## Expectation
- What the person sees and enters: nothing more than an uninstall of today [1].
- When it is refused: nothing is refused.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - A first-form record names skills, plays, commands and agents by name; each is taken out of the coding tool's folders, with Garura's instructions written beside the project's own [2].
  - A first-form record's names are not checked to stay inside the project, so a name that climbs out of the coding tool's folder is followed: suspected defect D20 [2] [3].
  - A record from before context was called context names the memory tool and the memory guide, and both go; the older guide's block in a shared instructions file goes too [1] [4] (proven by [5] [6]).
  - The folder where an earlier install laid the tool goes when it is empty [7].
- Acceptance criteria:
  - Given a record that names the memory tool and the memory guide, when the person uninstalls, then both are gone [1] (proven by [5])
  - Given a shared instructions file with the older guide's block, when the block is taken out, then only the project's own lines stay [4] (proven by [6])
  - Must never: an older install's pages on the machine are removed, also with the purge [1] (proven by [5])
  - Must never: the project's own instructions file is removed for a first-form record [2] (not proven by a test)
- Example: Ravi uninstalls a project installed in the time of memory; the memory tool and its guide go, and the older pages on his machine stay.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/uninstall-garura/SKILL.md:27-28
- [2] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:174-181
- [3] code: garura:core/components/plays/uninstall-garura/SKILL.md:38-39
- [4] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:84-91
- [5] test: garura:core/components/plays/install-garura/scripts/test_install.py:961-972
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:917-922
- [7] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:221

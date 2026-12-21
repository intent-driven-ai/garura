# Feature: Show what an uninstall would remove, changing nothing

Serves: bi-28   ·   Stage: confirmed - 2026-12-21

## Intent
Before anything goes, the person sees what an uninstall would remove and put back, and nothing in the project or on the machine changes.

## Context
- Who: a person of a team leaving Garura, at a terminal in a clone of Garura [1].
- Depends on: A4.
- Read first: the capability's rules.
- Out of scope: a yes before the removal, which Show what goes and what stays, and remove on a yes covers (R47).

## Expectation
- What the person sees and enters: the project's folder and the dry run; each part that would go, each part that would be put back, and "done — would remove <n> item(s) (dry run)" [2] [3].
- When it is refused:
  - Show what would go > the folder is not there
  - Show what would go > the record cannot be read
  - Show what would go > there is no record
- What the product keeps: nothing; the install record stays [2].
- What it sends: nothing.
- Rules:
  - The admin tool uses the dry run to show the person the reach of the removal first, and prefers it when unsure [2] [4].
  - The count of a dry run is the count the removal would give [3].
- Acceptance criteria:
  - Given an install with a part the person had kept beside, when the person runs the dry run, then the kept part is still beside [2] (proven by [5])
  - Given an install, when the person runs the dry run, then the context tool and its guide are still in place [2] (proven by [6])
  - Must never: a dry run removes, moves or writes a file [2] (proven by [5] [6])
  - Must never: a dry run removes the install record [2] (not proven by a test)
- Example: Ana runs the dry run on the shop's project, reads the list and the count, and finds the project exactly as it was.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/uninstall-garura/SKILL.md:9-12
- [2] code: garura:core/components/plays/uninstall-garura/SKILL.md:81-83
- [3] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:246-249
- [4] code: garura:core/components/plays/uninstall-garura/SKILL.md:107
- [5] test: garura:core/components/plays/install-garura/scripts/test_install.py:788-792
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:938-943

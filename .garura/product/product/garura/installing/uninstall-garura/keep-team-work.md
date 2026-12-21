# Feature: Keep what the team made

Serves: bi-28   ·   Stage: confirmed - 2026-12-21

## Intent
Uninstall leaves every piece of the team's work in the project and on the machine, and takes away only the folders it emptied.

## Context
- Who: the product, for the person who uninstalls [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the coding tool's machine-wide settings (fn-purge-host-settings).

## Expectation
- What the person sees and enters: for the pages an older install laid on the machine, "left <folder> as it is: an older install laid it, and Garura no longer uses it" [2].
- When it is refused:
  - Leave what the team made > a folder still holds work
- What the product keeps: short-term context, the project's context, the product model, the parts moved aside, Phoenix context's copy on the machine and the pages an older install laid there, all as they were [1] [3] [4].
- What it sends: nothing.
- Rules:
  - What stays in the project: each issue's notes, plans and evidence; the project's context; the product model and Garura's folder around them [1] [5].
  - What stays on the machine: Phoenix context, which other projects use, and the pages an older install laid, also with the purge [3] [2].
  - A folder goes only when it is empty once the removal is done [5].
- Acceptance criteria:
  - Given a plan in an issue's folder, when the person uninstalls, then the plan is still there [1] (proven by [6])
  - Given a page in the project's context, when the person uninstalls, then it is still there [1] (proven by [7])
  - Given an older install's pages on the machine, when the person uninstalls with or without the purge, then each page reads as before [2] (proven by [8] [9])
  - Must never: a file of the team's work is removed [1] (proven by [6] [7])
  - Must never: Phoenix context or an older install's pages on the machine are removed [3] (proven by [9])
- Example: Ravi uninstalls Garura; the issue folders with his plans and the shop's product model stay, and the empty folder of tools is gone.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/uninstall-garura/SKILL.md:30-35
- [2] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:198-202
- [3] code: garura:core/components/plays/uninstall-garura/SKILL.md:61-65
- [4] document: garura:README.md:220
- [5] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:210-227
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:924-930
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:932-936
- [8] test: garura:core/components/plays/install-garura/scripts/test_install.py:833-845
- [9] test: garura:core/components/plays/install-garura/scripts/test_install.py:951-959

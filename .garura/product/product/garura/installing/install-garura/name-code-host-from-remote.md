# Feature: Name where issues live from the project's own remote

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
New settings name where issues and pull requests live from the project's remote address, so nothing has to guess it later.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: settings that are there already (fn-keep-settings-add-missing).

## Expectation
- What the person sees and enters: nothing to enter; the remote is read [2].
- When it is refused: nothing is refused.
- What the product keeps: the tracker setting, and its host's owner, name and address; the project's name and the type Project [1].
- What it sends: nothing.
- Rules:
  - A remote on GitHub names GitHub; any other host is GitLab, with the group path as the owner and a host of its own written down [1] [2] (proven by [3] [4]).
  - With no remote, issues and pull requests are files in the project, and the setting says how to switch later [5] (proven by [6]).
  - A remote that cannot be read counts as none [2].
  - Only settings written new are filled this way [7].
- Acceptance criteria:
  - Given a GitHub remote, when the settings are written new, then they name GitHub with its owner and name [1] (proven by [3])
  - Given a GitLab remote in a nested group, when they are written new, then they name GitLab with the group path [1] (proven by [4])
  - Given no remote, when they are written new, then they name files in the project and how to switch [5] (proven by [6])
  - Must never: the tracker of settings that are there already is filled from the remote [7] (not proven by a test)
  - Must never: a remote that cannot be read stops the install [2] (not proven by a test)
- Example: the shop's remote is on GitHub under its team; the new settings name GitHub, that team and the shop.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/scripts/install.py:171-204
- [2] code: garura:core/components/plays/install-garura/scripts/install.py:145-163
- [3] test: garura:core/components/plays/install-garura/scripts/test_install.py:1760-1767
- [4] test: garura:core/components/plays/install-garura/scripts/test_install.py:1768-1774
- [5] code: garura:core/components/plays/install-garura/scripts/install.py:166-168
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:1775-1783
- [7] code: garura:core/components/plays/install-garura/scripts/install.py:313-317

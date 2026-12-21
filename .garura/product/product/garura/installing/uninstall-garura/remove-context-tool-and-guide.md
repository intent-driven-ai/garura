# Feature: Take out the context tool with its guide

Serves: bi-28   ·   Stage: confirmed - 2026-12-21

## Intent
Uninstall takes out the context tool, its settings and the guide every agent read, and from an instructions file the project shares only Garura's marked block.

## Context
- Who: the product, for the person who uninstalls [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: short-term and project context, which are the team's work (fn-keep-team-work).

## Expectation
- What the person sees and enters: nothing to enter; each item counts in the run's total [2].
- When it is refused:
  - Take out the context tool and its guide > the instructions file holds no block of Garura's
- What the product keeps: nothing; the context tool's settings go with the tool [1].
- What it sends: nothing.
- Rules:
  - The tool's folder goes, and with it a half copy a re-install that stopped part way left beside it [3] (proven by [4]).
  - The guide goes as a file when the install laid it as one; when the install wrote it as a marked block into the project's own instructions file, only the block goes and the rest stays [1] [5] (proven by [6]).
  - A file that holds nothing once the block is out is removed [5].
- Acceptance criteria:
  - Given an install, when the person uninstalls, then the context tool and the guide are gone [1] (proven by [7])
  - Given a stopped re-install's half copy of the tool, when the person uninstalls, then it is gone too [3] (proven by [4])
  - Given the project's own instructions file with Garura's block in it, when the person uninstalls, then the file reads as it did before the block [5] (proven by [6])
  - Must never: a line of the project's own instructions outside Garura's block is changed [5] (proven by [6])
  - Must never: the tool is left behind when the install recorded it [3] (proven by [7])
- Example: Ravi's project shares one instructions file with another coding tool; after the uninstall it reads "Our own rules / Keep it simple." and nothing else.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/uninstall-garura/SKILL.md:50-53
- [2] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:246-249
- [3] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:122-132
- [4] test: garura:core/components/plays/install-garura/scripts/test_install.py:945-949
- [5] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:94-119
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:907-915
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:901-905

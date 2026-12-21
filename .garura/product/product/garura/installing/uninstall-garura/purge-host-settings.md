# Feature: Remove the coding tool's machine-wide settings only when asked

Serves: bi-28   ·   Stage: confirmed - 2026-12-21

## Intent
With the purge, uninstall also removes the coding tool's machine-wide settings the install record names; without it, they stay and the run says so.

## Context
- Who: a person of a team leaving Garura, at a terminal in a clone of Garura [1].
- Depends on: A4, Q17.
- Read first: the capability's rules.
- Out of scope: the team's work, Phoenix context and an older install's pages on the machine, which the purge never removes (fn-keep-team-work).

## Expectation
- What the person sees and enters: the purge, which the admin tool uses only when the person clearly wants the settings gone, and confirms first [2]; "purged host config <path>" for each setting removed [3].
- When it is refused:
  - Purge the coding tool's settings > the purge was not asked
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - Only the settings files the record names go, by their exact place [3].
  - An install for the coding tool supported today writes no machine-wide settings, so its record names none and the purge removes nothing more [4] [5].
  - The tool's own words say the purge also removes the shared context, or the issue folders; it removes neither (Q17) [6] [7] [8].
- Acceptance criteria:
  - Given a record that names machine-wide settings, when the person uninstalls without the purge, then each stays and the run names it [3] (not proven by a test)
  - Given that record, when the person uninstalls with the purge, then each named setting is gone [3] (not proven by a test)
  - Given an older install's pages on the machine, when the person uninstalls with the purge, then they stay [7] (proven by [9])
  - Must never: the purge removes the team's work or any context [7] [8] (proven by [9])
  - Must never: a machine-wide setting goes without the purge [3] (not proven by a test)
- Example: Ravi uninstalls without the purge from a project the other coding tool once had; the run says it kept that tool's settings, and how to remove them.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/uninstall-garura/SKILL.md:9-12
- [2] code: garura:core/components/plays/uninstall-garura/SKILL.md:71-72
- [3] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:166-173
- [4] code: garura:core/components/plays/install-garura/scripts/adapters/claude.py:139-141
- [5] code: garura:core/components/plays/install-garura/scripts/persons_files.py:178
- [6] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:235-236
- [7] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:198-202
- [8] code: garura:core/components/plays/uninstall-garura/SKILL.md:3
- [9] test: garura:core/components/plays/install-garura/scripts/test_install.py:833-845

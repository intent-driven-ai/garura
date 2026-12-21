# Feature: Show what goes and what stays, and remove on a yes

Recommended: R47, from a document

Serves: bi-28   ·   Stage: confirmed - 2026-12-21

## Intent
Before an uninstall removes anything, it shows the list of what goes and what stays, and it removes exactly what the install record names only on the person's yes [1].

## Context
- Who: a person of a team leaving Garura [1].
- Depends on: A4.
- Read first: the capability's rules; Show what an uninstall would remove, changing nothing; Keep what the team made.
- Out of scope: taking Garura out through the one line, which Take Garura out through the one line covers (R48).

## Expectation
- What the person sees and enters: the list of what goes and the list of what stays, the team's work, its product model and its own files among what stays; then their yes or no [1].
- When it is refused:
  - Uninstall > the folder is not there
  - Uninstall > the record cannot be read
  - Uninstall > there is no record
- What the product keeps: nothing; on a yes the install record goes last, as the uninstall does today [1].
- What it sends: nothing.
- Rules:
  - Nothing in the project changes before the person's yes [1].
  - On a yes the uninstall removes exactly what the record names, and keeps the team's work, its product model and its own files [1].
  - Today the uninstall removes without asking, and the list comes only from a separate dry run (fn-show-removal-first) [2].
- Acceptance criteria:
  - Given an install, when an uninstall starts, then the person sees what goes and what stays before anything changes [1]
  - Given the person says no, when the uninstall ends, then the project is as it was [1]
  - Given the person says yes, when the uninstall ends, then nothing the record names is left and the team's work, product model and own files are where they were [1]
  - Must never: an uninstall removes a file before the person's yes [1]
  - Must never: an uninstall removes a file the record does not name [1]
- Example: Ana starts the uninstall on the shop's project, reads that the commands and the context tool go and the product model stays, says yes, and only the listed parts are gone.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:32
- [2] code: garura:core/components/plays/uninstall-garura/SKILL.md:78-83

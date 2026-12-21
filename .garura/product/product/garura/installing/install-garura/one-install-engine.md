# Feature: Install through one engine from either way in

Recommended: R44, from a document

Serves: bi-26, bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
Whichever way a person comes in, the one line or the admin tool, one set of steps lays the same parts and keeps the same record with the version, so a project installed one way upgrades the other way and loses nothing [1].

## Context
- Who: the product, for the person who installs or upgrades [1].
- Depends on: A3.
- Read first: the capability's rules; Record what the install laid; Take out the parts the version dropped or renamed.
- Out of scope: choosing a kind of install (R38); taking Garura out, which uninstall does.

## Expectation
- What the person sees and enters: what each way in asks today; nothing new [1].
- When it is refused:
  - Install with one line > the version does not exist
  - Install from a clone > the clone is no Garura
- What the product keeps: the install record, with the version, from either way in [1] [2].
- What it sends: nothing.
- Rules:
  - One engine does every install; the one line and the admin tool are two ways into it [1].
  - Both ways keep the install record with the version, and both take out what the version dropped [1] [2].
  - Today only the one line writes the version, and only the admin tool takes out what the version dropped [2].
- Acceptance criteria:
  - Given the same version, when a project is installed with the one line and another with the admin tool, then both get the same parts and the same record [1]
  - Given an install from a clone, when it ends, then the record holds the version [2]
  - Given a part the last record lists that the version dropped, when the one line upgrades the project, then the part is taken out [1] [2]
  - Must never: the two ways lay different parts from the same version [1]
  - Must never: an install ends with no version on its record [2]
- Example: Priya's shop was installed with the one line; Ravi upgrades it from his clone, the record lists the same commands with the new version, and the play the version dropped is gone.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:9
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:35

# Feature: Take Garura out through the one line

Recommended: R48, from a document

Serves: bi-28   ·   Stage: confirmed - 2026-12-21

## Intent
A team that installed Garura with the one line takes it out through that same way in, with no copy of Garura's source, and the uninstall still removes only what the install record names [1].

## Context
- Who: a person of a team that installed with the one line, in the project's folder [1].
- Depends on: A3.
- Read first: the capability's rules; Show what goes and what stays, and remove on a yes.
- Out of scope: what the uninstall removes and keeps, which the other features of this capability hold; one install engine behind both ways in (R44).

## Expectation
- What the person sees and enters: the one line, asked to take Garura out, in the project's folder; then what the uninstall shows today [1].
- When it is refused:
  - Uninstall > the record cannot be read
  - Uninstall > there is no record
- What the product keeps: nothing; the install record goes last, as the uninstall does today [1].
- What it sends: nothing.
- Rules:
  - Both ways in can take Garura out again; the one line needs no copy of Garura's source [1].
  - Taken out through the one line, Garura removes the same parts the uninstall from a clone removes [1].
  - Today only the admin tool, run from a clone, takes Garura out (A4).
- Acceptance criteria:
  - Given a project installed with the one line and no copy of Garura's source on the machine, when the person takes Garura out through the one line, then nothing the install record names is left [1]
  - Given the same project, when it is taken out through the one line or from a clone, then the same parts go and the same parts stay [1]
  - Must never: taking Garura out through the one line removes a file the record does not name [1]
- Example: Priya installed the shop's project with the one line; she takes Garura out the same way, with no clone, and the team's work and product model stay.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:21

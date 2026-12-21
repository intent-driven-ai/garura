# Feature: Choose a kind of install

Recommended: R38, from a document

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
The team chooses what the project gets by a kind of install, the full set for a product project or a smaller set, and later by named commands, so the project carries only the parts it uses [1].

## Context
- Who: the team that installs or upgrades [1].
- Depends on: none.
- Read first: the capability's rules; Install through one engine from either way in.
- Out of scope: the parts each command calls, which arrive with it; taking Garura out, which uninstall does.

## Expectation
- What the person sees and enters: the kind of install, or the named commands, they choose [1].
- When it is refused: none.
- What the product keeps: the choice, on the install record [1].
- What it sends: nothing.
- Rules:
  - A kind of install is a named set of parts; the full set is one kind [1].
  - Each chosen command arrives with the workers it calls [1].
  - Built once and dropped: today there is one set of parts, every command, skill and agent, and the old choice of scope is gone [2].
- Acceptance criteria:
  - Given the smaller kind of install, when Garura is installed, then the project gets only the parts of that kind [1]
  - Given one named command, when Garura is installed, then the command and every worker it calls are laid [1]
  - Must never: a chosen command arrives without a worker it calls [1]
- Example: a team that builds its own tools chooses the smaller kind; its project gets those parts and not the full set.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:28
- [2] code: garura:core/components/plays/install-garura/SKILL.md:160-161

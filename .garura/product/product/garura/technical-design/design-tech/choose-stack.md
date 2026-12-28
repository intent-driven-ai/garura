# Feature: Choose the stack

Serves: bi-40   ·   Stage: confirmed - 2026-12-21

## Intent
The design names what the product is built with, each part with its version and the official page that backs it, and keeps whatever the repository already uses.

## Context
- Who: the product, as the tech lead [1].
- Depends on: none.
- Read first: bi-6; Go on past a missing architecture choice.
- Out of scope: arguing a technology the repository or the person already chose.

## Expectation
- What the person sees and enters: nothing; the stack stands in the design they approve [1].
- When it is refused: never.
- What the product keeps: the stack of the technical design [1].
- What it sends: nothing.
- Rules:
  - When a run starts, a script reads what the repository already uses: its dependencies and versions, the test command, linters, the build pipeline, a quality bar and records that are there [2].
  - What the repository or the person names is used at its version; when the product cannot work with it, it stays and becomes a question; otherwise the smallest stack that does the job [1].
  - Each part cites one official page, or says UNVERIFIED [1] [3].
  - A dependency the repository uses and the design does not name is a warning [4].
- Acceptance criteria:
  - Given a stack line with neither an address nor UNVERIFIED, when the check runs, then it fails [3] (proven by [5])
  - Given a repository with dependency files, when the run starts, then what it uses is read with its versions [2] (proven by [6])
  - Given a dependency the design drops, when the check runs, then it warns [4] (proven by [6])
  - Must never: a technology the repository already uses is replaced in silence [1] [4] (proven by [6])
  - Must never: a choice cites a page that is not official [1] (not proven by a test)
- Example: a repository already uses a web framework at version 4; the design keeps it, cites its official page, and marks one small library UNVERIFIED.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/skills/author-tech-design/SKILL.md:23-30
- [2] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:250-329
- [3] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:415-425
- [4] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:427-432
- [5] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:301-306
- [6] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:307-321

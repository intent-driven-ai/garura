# Feature: Store every thing the product keeps

Serves: bi-40   ·   Stage: confirmed - 2026-12-21

## Intent
Every thing the product model says the product keeps gets its own place in the design's storage, with the rules that keep it correct held where the data lives.

## Context
- Who: the product, as the tech lead [1].
- Depends on: none.
- Read first: bi-6; what the product model keeps.
- Out of scope: what the product keeps, which the product model decides.

## Expectation
- What the person sees and enters: one entry for each thing, named as the product model names it: its fields and kinds, what is unique, what must never be stored, how long it is kept, and its states [1].
- When it is refused: never.
- What the product keeps: the storage of the technical design [1].
- What it sends: nothing.
- Rules:
  - A rule that protects correctness, such as a unique key or a check, sits where the data lives when the stack allows; one that stays in code says why [1] [2].
  - A thing is matched to its entry by its name [3].
- Acceptance criteria:
  - Given a thing with no storage entry, when the check runs, then it fails naming the thing [3] (proven by [4])
  - Given every thing with its entry, when the check runs, then it passes [3] (proven by [5])
  - Must never: a thing the model keeps is left with no storage [3] (proven by [4])
  - Must never: what must never be stored is left unsaid for a thing that holds it [1] (not proven by a test)
- Example: the model keeps an appointment; its entry says the start and the physiotherapist together are unique, and that no note about health is stored.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/skills/author-tech-design/SKILL.md:33-35
- [2] document: garura:core/components/commands/design-tech/reference/ice.md:44
- [3] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:434-442
- [4] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:323-326
- [5] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:236-241

# Feature: Give every action an interface

Serves: bi-40   ·   Stage: confirmed - 2026-12-21

## Intent
Every live action of the product model gets one interface, and every refusal a person sees exactly one error code from one list, so a builder never decides how an action is called or says no.

## Context
- Who: the product, as the tech lead [1].
- Depends on: none.
- Read first: bi-6; the Actions tables.
- Out of scope: wording a refusal, which stays in the Actions table.

## Expectation
- What the person sees and enters: one table for each capability, one row for each action: how it is called, its input with the feature page's limits, its result, how a retry is recognised, and its error codes [1].
- When it is refused: never.
- What the product keeps: the interfaces and the one error list of the technical design [1].
- What it sends: nothing.
- Rules:
  - A superseded or dropped capability, and the sources of the model, need no interface [2].
  - A refusal is named by its row or its message; one no person sees needs no code [2] (proven by [3]).
  - A code is in capital letters joined by underscores and stands in the one error list [2].
  - A later change adds a code and never changes what one means [1].
- Acceptance criteria:
  - Given an action with no interface, when the check runs, then it fails naming the action [2] (proven by [4])
  - Given a refusal with two codes, when the check runs, then it fails [2] (proven by [4])
  - Given an interface with no retry, when the check runs, then it fails [2] (proven by [4])
  - Must never: a code outside the one error list passes [2] (proven by [4])
  - Must never: an interface no action needs is written [1] (not proven by a test)
- Example: "Cancel an appointment" gets one row; its refusal "the visit has started" maps to one code, and a repeat with the same key returns the first answer.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/skills/author-tech-design/SKILL.md:36-45
- [2] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:356-413
- [3] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:262-269
- [4] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:251-299

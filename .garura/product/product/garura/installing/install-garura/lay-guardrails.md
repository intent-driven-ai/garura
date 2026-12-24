# Feature: Lay guardrails with the install

Recommended: R39, from a document

Serves: bi-26   ·   Stage: confirmed - 2026-12-24

## Intent
The install lays the guardrails that keep an agent from doing a command's work without the command, in every project, so no agent skips the steps and checks a command holds [1].

## Context
- Who: the product, for the team that installs [1].
- Depends on: A41.
- Read first: the capability's rules.
- Out of scope: what each guardrail stops, which the commands decide.

## Expectation
- What the person sees and enters: the guardrails laid, and a question before any change to the team's own coding tool settings [1].
- When it is refused: none.
- What the product keeps: the guardrails, on the install record [1].
- What it sends: nothing.
- Rules:
  - Every install lays the guardrails, in every project [1].
  - The install changes the team's own coding tool settings only on the person's yes [1]. One exception: where code repositories are set, it adds the line fn-judge-executor-by-own-changes names, and says so [2] (A41).
- Acceptance criteria:
  - Given a project, when Garura is installed, then the guardrails are laid and the record lists them [1]
  - Given the person says no to a change of their coding tool settings, when the install ends, then those settings are as they were [1]
  - Must never: the team's own coding tool settings change with no yes, but for that one line [1] [2]
- Example: Priya installs Garura; the guardrails are laid and listed, and the install asks before it adds a line to her coding tool's settings.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:30
- [2] document: design-2026-12-24-code-apart.md:75-77

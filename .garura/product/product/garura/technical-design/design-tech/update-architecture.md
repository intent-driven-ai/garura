# Feature: Update the architecture as the project changes

Recommended: R3, from a document

Serves: bi-6, bi-7   ·   Stage: confirmed - 2026-12-21

## Intent
When the project outgrows its architecture, a person confirms an update to the design, and what held before stays readable with why it changed.

## Context
- Who: a tech lead or a developer, who confirms the update [1].
- Depends on: none.
- Read first: bi-6, bi-7; Go on past a missing architecture choice.
- Out of scope: the first design of the product; accepting a record outside a run of the design (R4, rejected).

## Expectation
- What the person sees and enters: the update proposed, what held before and why it changes; they confirm it, change it or refuse it [1].
- When it is refused: never.
- What the product keeps: the design, updated; what held before, readable, with why it changed [1].
- What it sends: nothing.
- Rules:
  - The architecture is set once for the project and updated as the project changes [2].
  - An update holds only once a person confirmed it [1].
- Acceptance criteria:
  - Given a design the project has outgrown, when a person confirms an update, then the design holds the new choice and what held before stays readable with why it changed [1]
  - Given an update no person has confirmed, when later work reads the design, then it finds what held before [1]
  - Must never: what held before is erased by an update [1]
  - Must never: an update holds without a person's yes [1]
- Example: the product outgrows one shared store; the architect confirms a second store, and the design still shows the shared store and why it no longer fits.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/design-technology-architecture/capability.md:16
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/design-technology-architecture/capability.md:10

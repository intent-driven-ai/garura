# Feature: Refine an idea into a one-pager

Serves: bi-38   ·   Stage: confirmed - 2026-12-21

## Intent
An idea that names a solution but leaves the need open becomes, by the owner's own choices, a one-page brief the model is then written from.

## Context
- Who: a product owner at the keyboard [1].
- Depends on: none.
- Read first: bi-1; Interview the owner when the input is thin.
- Out of scope: writing the model, which starts only after the owner's yes to the one-pager.

## Expectation
- What the person sees and enters: first the variations, then the directions, then the one-pager, each on its own page; they pick each time [2] [3].
- When it is refused:
  - Answer a page > the reply decides nothing
- What the product keeps: the one-pager, as a source of the model [2].
- What it sends: each set of options, with the one the product would take and why [3].
- Rules:
  - It starts when the input names a solution or a concept and leaves open which shape it should take [2].
  - Five to eight variations, each through a named lens; then two or three directions; then one page with the problem, the direction, the assumptions, the smallest useful scope and what is not done [4].
- Acceptance criteria:
  - Given an idea such as "an app that ...", when the run starts, then the owner is shown the variations before anything else [2] (not proven by a test)
  - Given the owner's yes to the one-pager, when the model is written, then it is written from the one-pager [2] (not proven by a test)
  - Must never: a page of the model is written before the owner's yes to the one-pager [2] (not proven by a test)
  - Must never: more than eight variations are shown [4] (not proven by a test)
- Example: an owner types "what if our shop rented tools"; they pick the variation of weekend hire, then the direction for neighbours, and say yes to its one-pager.

## Sources
- Checked against: garura 025280d38acb23c0ac5fc551b6cdb2e9e61ebd1e
- [1] document: garura:core/components/commands/specify-product/reference/ice.md:26
- [2] code: garura:core/components/agents/product-manager.md:48-61
- [3] code: garura:core/components/commands/specify-product/reference/asking.md:10-13
- [4] code: garura:core/components/skills/propose-intent-options/SKILL.md:3

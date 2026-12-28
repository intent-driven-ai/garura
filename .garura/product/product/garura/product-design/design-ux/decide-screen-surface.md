# Feature: Decide whether the product has a screen

Serves: bi-39   ·   Stage: confirmed - 2026-12-21

## Intent
When no person uses the product through a screen, the run writes one page that says why and ends, drawing nothing.

## Context
- Who: the product decides, as the UX designer; a designer or a product owner reads the page [1].
- Depends on: none.
- Read first: bi-4; the rules of Design the screens and flows.
- Out of scope: what a product with a screen gets.

## Expectation
- What the person sees and enters: one page: what the product is, the lines of the model that say so, and what would change the answer [2].
- When it is refused: never.
- What the product keeps: the no-screen page [2].
- What it sends: nothing.
- Rules:
  - A product has a screen when a persona of its model uses it through a web page, an app, a kiosk or an email they act on; it has none when every user is another program or a developer [2].
  - With that page alone, the run ends with no stop for the person [3] [4].
- Acceptance criteria:
  - Given the no-screen page alone, when the check runs, then it passes [5] (proven by [6])
  - Given a product no persona uses through a screen, when the design is done, then the no-screen page is the only change and the run ends [3] (proven by [7])
  - Must never: the no-screen page stands beside a flow or a page of screens [5] (proven by [8])
  - Must never: the no-screen page is blank [5] (not proven by a test)
- Example: a library that reads dates has only developers as users; the run writes one page citing the line of its model that says so, and ends.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/design-ux/SKILL.md:47-52
- [2] code: garura:core/components/skills/author-ux-design/SKILL.md:41-50
- [3] code: garura:core/components/commands/design-ux/SKILL.md:65-66
- [4] code: garura:core/components/commands/design-ux/reference/run.yaml:85-91
- [5] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:594-603
- [6] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:261-266
- [7] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:167-175
- [8] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:268-271

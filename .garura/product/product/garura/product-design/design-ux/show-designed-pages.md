# Feature: Show the screens in the product's own look

Serves: bi-39   ·   Stage: confirmed - 2026-12-21

## Intent
With designed pages, the screens carry the colour roles, type scale and spacing of the design system, and no pair of colours too pale to read passes.

## Context
- Who: the product draws; a designer or a product owner looks [1].
- Depends on: none.
- Read first: Draw screens a person clicks through; Write the design system the screens follow.
- Out of scope: the clicks and links of the pages.

## Expectation
- What the person sees and enters: with wireframes, grey pages; with designed pages, the product's colours, type and spacing, and a dark look only when the design system gives dark values [1] [2] [3].
- When it is refused:
  - Design the screens > the check still fails after its one round of fixes
- What the product keeps: nothing beyond the drawn pages.
- What it sends: nothing.
- Rules:
  - Text needs a contrast of 4.5:1 on what it stands on; borders and the focus ring 3:1 [4].
  - Every colour role needs a value, and the type scale the body and the main heading size [1].
  - Pages drawn as designed stay so until a person sets another value [5].
- Acceptance criteria:
  - Given designed pages, when they are drawn, then they carry the design system's values, and wireframes are grey [1] (proven by [6])
  - Given dark values, when a role has none, then the check fails [1] (proven by [7])
  - Given pages drawn as designed, when they are drawn again with no value a person set, then they stay designed [5] (proven by [8])
  - Must never: a text colour below 4.5:1 on what it stands on passes [4] (proven by [9])
  - Must never: a colour role with no value passes [1] (proven by [9])
- Example: a shop's muted text is too pale on white; the check names the pair and the design system gets a darker grey.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/commands/design-ux/scripts/build_screens.py:366-398
- [2] code: garura:core/components/commands/design-ux/scripts/build_screens.py:578-590
- [3] document: garura:README.md:23-26
- [4] code: garura:core/components/commands/design-ux/scripts/build_screens.py:291-296
- [5] code: garura:core/components/commands/design-ux/scripts/build_screens.py:901-910
- [6] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:305-313
- [7] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:315-320
- [8] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:333-337
- [9] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:322-327

# Feature: Draw screens a person clicks through

Serves: bi-39   ·   Stage: confirmed - 2026-12-21

## Intent
With wireframes or designed pages, a script draws each flow as one page and an index of every flow by person, which a person opens with a double-click and steps through by the screens' own buttons and links.

## Context
- Who: the product draws; a designer or a product owner opens the pages [1].
- Depends on: none.
- Read first: bi-4; Design a flow for every live feature.
- Out of scope: the look of the pages.

## Expectation
- What the person sees and enters: an index of every flow and screen by person, with their features; each flow one page, its states above each screen, with a desk and a phone width [2] [3]. A double-click opens it [4].
- When it is refused:
  - Draw the screens > a source cannot be drawn
- What the product keeps: a drawn page [1].
- What it sends: nothing.
- Rules:
  - No page runs a script, loads anything or reaches outside its folder; every link leads somewhere and every input has a label [5].
  - A page that is not what its source gives now, or has no source, fails the check [6].
  - A source that cannot be drawn is named by its line and not written [7] (proven by [8]).
- Acceptance criteria:
  - Given two flows of one person, when they are drawn, then the index lists each flow and screen under that person with its features [2] (proven by [9])
  - Given a screen, when it is drawn, then each of its states can be seen [3] (proven by [10])
  - Given a page changed by hand, when the check runs, then it fails [6] (proven by [11])
  - Must never: a page holds a script or an address outside its folder [5] (proven by [11])
  - Must never: words of the product model run as code on a page [5] (proven by [12])
- Example: Book a visit and Cancel a visit stand under Patient on the index.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1-12
- [2] code: garura:core/components/commands/design-ux/scripts/build_screens.py:997-1018
- [3] code: garura:core/components/commands/design-ux/scripts/build_screens.py:958-995
- [4] code: garura:core/components/commands/design-ux/reference/run.yaml:27
- [5] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1037-1088
- [6] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1021-1034
- [7] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1091-1105
- [8] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:273-286
- [9] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:214-223
- [10] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:225-236
- [11] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:288-302
- [12] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:259-271

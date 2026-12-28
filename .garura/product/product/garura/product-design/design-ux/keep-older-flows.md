# Feature: Count a flow written before as words

Serves: bi-39   ·   Stage: confirmed - 2026-12-21

## Intent
A design made before the flows had sources still passes: each older flow page counts for its features until a run writes the source of that flow, and the two never stand side by side.

## Context
- Who: the product checks; a designer or a product owner opens the index [1].
- Depends on: none.
- Read first: Design a flow for every live feature.
- Out of scope: turning an older page into a source.

## Expectation
- What the person sees and enters: on the index, the older flows under their own heading, each linking to its page [1].
- When it is refused:
  - Design the screens > the check still fails after its one round of fixes
- What the product keeps: an older flow page, as it is [2].
- What it sends: nothing.
- Rules:
  - An older flow page holds each screen under its own heading, the four states, and the accessibility floor [2].
  - An older page and a source of the same flow fail the check [3] [5].
- Acceptance criteria:
  - Given an older flow page that covers a feature and no source of that flow, when the check runs, then it passes [2] (proven by [4])
  - Given an older page and a source of the same flow, when the check runs, then it fails [3] (proven by [4])
  - Must never: an older page with a screen that lacks a state passes [2] (not proven by a test)
  - Must never: an older page that leaves out a part of the floor passes [2] (not proven by a test)
- Example: a clinic's Cancel a visit was written as words last year; it still counts until a run writes its source.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1013-1015
- [2] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:238-286
- [3] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:636-638
- [4] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:376-408
- [5] document: garura:core/components/commands/design-ux/reference/ice.md:58

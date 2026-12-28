# Feature: State the accessibility floor of each flow

Serves: bi-39   ·   Stage: confirmed - 2026-12-21

## Intent
Each flow says how it meets the accessibility floor with its own controls: the keyboard path, the focus order, the labels, the contrast and the motion.

## Context
- Who: the product writes, as the UX designer; a builder reads [1].
- Depends on: none.
- Read first: bi-5; Write the design system the screens follow.
- Out of scope: auditing built screens, which later checks do.

## Expectation
- What the person sees and enters: an Accessibility part under each flow, one line for each of the five; a line may follow the design system when the design system states it [2] [3].
- When it is refused:
  - Design the screens > the check still fails after its one round of fixes
- What the product keeps: a flow's accessibility floor [2].
- What it sends: nothing.
- Rules:
  - The floor is WCAG 2.2 AA [1] [4].
  - Keyboard path: the Tab order, what each key does, no trap. Focus order: where focus lands when a screen opens, after an error, in and after a dialog. Labels: a visible label for each field, a name for each icon button, errors tied to their field. Contrast: never colour alone, targets at least 24 by 24 px. Motion: it stops when the person asks for less, nothing flashes over three times a second [1].
- Acceptance criteria:
  - Given a flow whose floor leaves out one of the five, when the check runs, then it fails [2] (proven by [5])
  - Given a flow with no Accessibility part, when the check runs, then it fails [2] (proven by [6])
  - Given a line that follows the design system, when the design system has no line for it, then the check fails [2] (proven by [7])
  - Must never: a drawn page holds an input with no label [8] (proven by [9])
  - Must never: a line of the floor with nothing after its name passes [3] (not proven by a test)
- Example: a booking flow says Tab goes from the times to the name to Book, and focus lands on the first wrong field after an error.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/skills/author-ux-design/SKILL.md:195-211
- [2] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:336-342
- [3] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:288-295
- [4] document: garura:core/components/commands/design-ux/reference/ice.md:18
- [5] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:295-297
- [6] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:299-302
- [7] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:356-360
- [8] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1037-1074
- [9] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:288-302

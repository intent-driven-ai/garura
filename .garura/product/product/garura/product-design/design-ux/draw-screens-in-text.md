# Feature: Draw the screens in text

Serves: bi-39   ·   Stage: proposed

## Intent
The features with no flow share one page of screens, a row for each screen, and with wires each screen is drawn in text a person reads at a glance.

## Context
- Who: the product writes, as the UX designer; a designer or a product owner reads [1].
- Depends on: none.
- Read first: bi-4; the rules of Design the screens and flows.
- Out of scope: the features that get a flow.

## Expectation
- What the person sees and enters: a row for each screen: who, what it shows, what the person can do, its features, no cell blank [1] [2]. With wires, each screen drawn at most 60 characters wide and 20 lines, its main action marked, and a line saying what shows when empty and where each refusal shows [1] [3].
- When it is refused:
  - Design the screens > the check still fails after its one round of fixes
- What the product keeps: the page of screens [2].
- What it sends: nothing.
- Rules:
  - When screen flows are off, the rows alone; the run names the page and ends [2] [4].
  - A feature with no flow says on its own feature page what the person sees and enters [5].
  - A feature a flow already shows needs no row [6].
  - The page of screens has no limit of words [7] (proven by [13]).
- Acceptance criteria:
  - Given wires, when a screen of the rows is not drawn or marks no main action, then the check fails [3] (proven by [8])
  - Given screen flows off, when the page holds the rows alone, then the check passes [2] (proven by [9])
  - Given a feature with no flow whose page does not say what the person sees, when the check runs, then it fails [5] (proven by [10])
  - Must never: the line under a drawing copies a refusal's message [3] (proven by [11])
  - Must never: a drawing over 75 characters wide or 25 lines passes [3] (proven by [12])
- Example: at light, Pick a time and My visits stand as two rows, each drawn in text.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/skills/author-ux-design/SKILL.md:52-83
- [2] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:565-585
- [3] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:519-563
- [4] code: garura:core/components/commands/design-ux/SKILL.md:67-68
- [5] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:489-496
- [6] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:615-618
- [8] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:425-431
- [9] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:452-463
- [10] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:412-418
- [11] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:433-436
- [12] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:438-445
- [7] person: statement-2026-12-28.md:4
- [13] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:447-450

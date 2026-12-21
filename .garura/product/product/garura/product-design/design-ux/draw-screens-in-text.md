# Feature: Draw the screens in text

Serves: bi-4   ·   Stage: confirmed - 2026-12-21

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
  - A feature a flow already shows needs no row [6]; the page is about 900 words, drawings not counted [7].
- Acceptance criteria:
  - Given wires, when a screen of the rows is not drawn or marks no main action, then the check fails [3] (proven by [8])
  - Given screen flows off, when the page holds the rows alone, then the check passes [2] (proven by [9])
  - Given a feature with no flow whose page does not say what the person sees, when the check runs, then it fails [5] (proven by [10])
  - Must never: the line under a drawing copies a refusal's message [3] (proven by [11])
  - Must never: a drawing over 75 characters wide or 25 lines passes [3] (proven by [12])
- Example: at light, Pick a time and My visits stand as two rows, each drawn in text.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/skills/author-ux-design/SKILL.md:52-83
- [2] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:581-602
- [3] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:535-579
- [4] code: garura:core/components/commands/design-ux/SKILL.md:66-67
- [5] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:505-512
- [6] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:632-635
- [7] code: garura:core/components/commands/_shared/word_limits.py:19
- [8] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:422-428
- [9] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:444-455
- [10] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:414-420
- [11] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:430-433
- [12] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:435-442

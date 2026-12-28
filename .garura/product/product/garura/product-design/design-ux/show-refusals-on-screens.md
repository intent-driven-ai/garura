# Feature: Show each refusal where it happens

Serves: bi-39   ·   Stage: confirmed - 2026-12-21

## Intent
Every refusal of a live feature shows in an error or empty state of a flow that names the feature, by its row of the Actions table, and its message comes from that one row.

## Context
- Who: the product writes, as the UX designer, and draws the message in [1] [2].
- Depends on: none.
- Read first: bi-5; Design a flow for every live feature.
- Out of scope: the wording of a refusal, which the product model owns.

## Expectation
- What the person sees and enters: in a state, the row, such as "Book a visit > the time is taken", where it shows and where the focus goes; the drawn page shows that row's message there [1] [2].
- When it is refused:
  - Design the screens > the check still fails after its one round of fixes
- What the product keeps: a screen's states [2].
- What it sends: nothing.
- Rules:
  - A refusal the Actions table gives no message gets a proposed one, marked "(proposed)", with a question [1].
  - A refusal no person sees needs no place on a screen [3].
  - On the page of screens, the name of an action alone stands for all its refusals [4].
- Acceptance criteria:
  - Given a refusal of a live feature named in no state of a flow that names the feature, when the check runs, then it fails [3] (proven by [5])
  - Given a state that names a row the Actions table does not hold, when the check runs, then it fails [3] (proven by [6])
  - Given a refusal named by its row, when the screens are drawn, then its message shows where the source says [2] (proven by [7])
  - Must never: a flow copies the message of a refusal [3] (proven by [8])
  - Must never: a message in a flow that does not name the feature counts for it [3] (proven by [9])
- Example: a patient's chosen time is taken; the Pick a time screen shows the row's message above the free times, and focus moves there.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/skills/author-ux-design/SKILL.md:185-188
- [2] code: garura:core/components/commands/design-ux/scripts/build_screens.py:762-795
- [3] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:450-486
- [4] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:519-563
- [5] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:194-196
- [6] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:249-251
- [7] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:238-244
- [8] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:243-247
- [9] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:201-205

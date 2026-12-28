# Feature: Design a flow for every live feature

Serves: bi-4, bi-5   ·   Stage: proposed

## Intent
Every live feature sits on a flow, one journey of one person toward one outcome, and every screen says what it is for and which features it serves.

## Context
- Who: the product writes, as the UX designer; a designer or a product owner reads [1].
- Depends on: none.
- Read first: bi-4, bi-5; the rules of Design the screens and flows.
- Out of scope: where a refusal shows; the accessibility floor.

## Expectation
- What the person sees and enters: each flow names its features, who, where they start and its pages; each screen its job, what stands on it, and its four states, each written or saying why it does not apply [2] [3].
- When it is refused:
  - Design the screens > the check still fails after its one round of fixes
- What the product keeps: a flow and its screens [2].
- What it sends: nothing.
- Rules:
  - A feature that is superseded or dropped gets no flow and may not be named [4].
  - In a flow of several features, each screen names the ones it serves [3].
  - A screen no live feature needs is not drawn [5].
  - A flow has no limit of words: the check neither fails nor warns about a long one [6] (proven by [12]).
- Acceptance criteria:
  - Given a live feature on no flow, when the check runs, then it fails [4] (proven by [7])
  - Given a screen with no Error state, or a blank one, when the check runs, then it fails [3] (proven by [8])
  - Given an Error state that does not apply and says why, when the check runs, then it passes [3] (proven by [9])
  - Must never: a flow names a feature that is superseded, dropped or not in the model [4] (proven by [10])
  - Must never: a screen with no job, or showing nothing, passes [3] (proven by [11])
- Example: a patient books a visit in one flow: Pick a time, Check and book, Booked.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/design-ux/SKILL.md:47-56
- [2] code: garura:core/components/commands/design-ux/scripts/build_screens.py:8-58
- [3] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:298-343
- [4] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:640-656
- [5] code: garura:core/components/skills/author-ux-design/SKILL.md:119-125
- [7] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:174-176
- [8] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:315-321
- [9] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:327-331
- [10] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:178-184
- [11] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:362-366
- [6] person: statement-2026-12-28.md:4
- [12] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:369-372

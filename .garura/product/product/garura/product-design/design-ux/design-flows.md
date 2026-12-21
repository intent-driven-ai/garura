# Feature: Design a flow for every live feature

Serves: bi-4, bi-5   ·   Stage: confirmed - 2026-12-21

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
  - A flow is about 400 words; over 500 fails [6].
- Acceptance criteria:
  - Given a live feature on no flow, when the check runs, then it fails [4] (proven by [7])
  - Given a screen with no Error state, or a blank one, when the check runs, then it fails [3] (proven by [8])
  - Given an Error state that does not apply and says why, when the check runs, then it passes [3] (proven by [9])
  - Must never: a flow names a feature that is superseded, dropped or not in the model [4] (proven by [10])
  - Must never: a screen with no job, or showing nothing, passes [3] (proven by [11])
- Example: a patient books a visit in one flow: Pick a time, Check and book, Booked.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/commands/design-ux/SKILL.md:46-55
- [2] code: garura:core/components/commands/design-ux/scripts/build_screens.py:8-58
- [3] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:301-346
- [4] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:657-674
- [5] code: garura:core/components/skills/author-ux-design/SKILL.md:119-125
- [6] code: garura:core/components/commands/_shared/word_limits.py:14-19
- [7] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:174-176
- [8] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:315-321
- [9] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:327-331
- [10] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:178-184
- [11] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:362-366

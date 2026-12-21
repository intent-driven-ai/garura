# Feature: Write the design system the screens follow

Serves: bi-5   ·   Stage: confirmed - 2026-12-21

## Intent
One short page says what in the repository the screens follow, and the layout grid, type scale, colour roles, spacing and components they use, never a second set beside one that exists.

## Context
- Who: the product writes, as the UX designer; a builder reads [1].
- Depends on: none.
- Read first: bi-5.
- Out of scope: building a component or writing a style.

## Expectation
- What the person sees and enters: Follows, Layout grid, Type scale, Colour roles, Spacing and Components used, with the navigation each person has and the states every screen shares when there are any [1] [2]. About 450 words: over it is a warning, over 562 an error [3].
- When it is refused:
  - Design the screens > the check still fails after its one round of fixes
- What the product keeps: the design system [1].
- What it sends: nothing.
- Rules:
  - What the repository already has is followed and named under Follows; when it has nothing, it says so and proposes the smallest set that does the job [1].
  - Components are named, never built [1] [4].
  - Fonts come from the repository or the person's machine, never from the network [1].
- Acceptance criteria:
  - Given a design system with a part missing or blank, when the check runs, then it fails [2] (proven by [5])
  - Given flows and no design system, when the check runs, then it fails [2] (proven by [6])
  - Given a state that follows the design system, when the design system gives no such shared state, then the check fails [7] (proven by [8])
  - Must never: a second colour set or type scale stands beside one the repository has [1] (not proven by a test)
  - Must never: a design system over 562 words passes [3] (not proven by a test)
- Example: a shop's repository has a theme file; the design system names it under Follows and uses its colours and type.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/skills/author-ux-design/SKILL.md:85-117
- [2] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:677-682
- [3] code: garura:core/components/commands/_shared/word_limits.py:18
- [4] document: garura:core/components/commands/design-ux/reference/ice.md:15-17
- [5] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:354-356
- [6] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:358-361
- [7] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:323-331
- [8] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:381-387

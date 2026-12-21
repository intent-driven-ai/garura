# Feature: Check accessibility against WCAG 2.2 AA

Serves: bi-22   ·   Stage: confirmed - 2026-12-21

## Intent
An accessibility auditor checks the built screens against WCAG 2.2 AA, with the bar's tools or by reading the source, and marks what only a person can confirm.

## Context
- Who: an accessibility auditor, started fresh, who never saw the build [1] [2].
- Depends on: none.
- Read first: bi-22, the screens of the product.
- Out of scope: a product with no screen (Skip a lens it cannot check).

## Expectation
- What the person sees and enters: a running address, when there is one [1].
- When it is refused:
  - Plan the lenses > no screen
  - Audit a lens > auditor stopped
- What the product keeps: the auditor's answer, as DATA.md names it [3].
- What it sends: nothing.
- Rules:
  - Deep mode, with a tool row of the bar or a running address; quick mode, reading the source, without [4] (proven by [5]).
  - It is given the screens, each flow with its states and its accessibility floor [6] [2].
  - Each violation maps to a WCAG 2.2 success criterion; what a screen reader announces is marked manual, never verified [7].
  - The lens fails on a Critical or High finding that is not manual and not potential impact; else it passes [8] (proven by [9]).
- Acceptance criteria:
  - Given a tool row in the bar, when planned, then the lens runs in deep mode [4] (proven by [5])
  - Given no tool and no address, when planned, then it runs in quick mode against WCAG 2.2 AA [4] (proven by [5])
  - Given a Critical finding marked manual, when judged, then the lens still passes [8] (proven by [9])
  - Must never: a finding the auditor could not confirm is reported as verified [7] (not proven by a test)
  - Must never: the lens runs on a product with no screen [4] (proven by [10])
- Example: a booking page's required field has no label; the axe run finds it, the auditor maps it to WCAG 1.3.1 at Critical, and the lens fails.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/SKILL.md:67-74
- [2] code: garura:core/components/agents/accessibility-auditor.md:20-27
- [3] code: garura:core/components/commands/validate-work/scripts/lens_run.py:55-60
- [4] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:154-158
- [5] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:137-143
- [6] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:162-164
- [7] code: garura:core/components/agents/accessibility-auditor.md:54-57
- [8] code: garura:core/components/commands/validate-work/scripts/verdict.py:102-104
- [9] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:64-70
- [10] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:129-135

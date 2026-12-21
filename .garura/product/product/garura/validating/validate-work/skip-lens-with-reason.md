# Feature: Skip a lens it cannot check, with its reason

Serves: bi-22   ·   Stage: confirmed - 2026-12-21

## Intent
A lens that has nothing to check against is skipped and says why, so no number, tool or check is ever made up to fill it.

## Context
- Who: the product, a script, while it plans the lenses [1].
- Depends on: none.
- Read first: bi-22, Plan which lenses run.
- Out of scope: writing the bar (/design-tech) or the eval (/shape-work).

## Expectation
- What the person sees and enters: in the verdict, each skipped lens with its reason [2].
- When it is refused:
  - Plan the lenses > no eval
  - Plan the lenses > no quality bar
  - Plan the lenses > no performance number
  - Plan the lenses > no usable row
  - Plan the lenses > no screen
- What the product keeps: each skipped lens with its reason, and each unusable row with what it lacks, in the lens plan [1].
- What it sends: nothing.
- Rules:
  - A speed row is used only when its rule holds a number and it names a command that measures it; a row without one is listed with "the row has no number" or "the row has no tool" [3] (proven by [4]).
  - Accessibility is skipped when the screens say the product has no screen [5] (proven by [6]).
  - Nothing stops the run: a missing bar, number, tool or eval only skips its lens [7] [8].
- Acceptance criteria:
  - Given a speed row with no number, when planned, then it is not used and says "the row has no number" [3] (proven by [4])
  - Given no quality bar and "--lens performance", when planned, then performance is skipped with the reason [1] (proven by [9])
  - Given a product with no screen, when planned, then accessibility is skipped with that reason [5] (proven by [6])
  - Must never: a lens with no usable number or tool runs on a number nobody set [3] (proven by [10])
  - Must never: a skipped lens gives no reason [11] [12] (proven by [13])
- Example: the bar says "keep responses small" with no number; speed is skipped; the verdict says why.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:136-161
- [2] code: garura:core/components/commands/validate-work/scripts/verdict.py:156-158
- [3] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:84-90
- [4] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:101-106
- [5] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:154-156
- [6] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:129-135
- [7] document: garura:core/components/commands/validate-work/reference/ice.md:47
- [8] person: Q5
- [9] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:122-125
- [10] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:108-114
- [11] document: garura:core/components/commands/validate-work/reference/ice.md:23
- [12] code: garura:core/components/commands/validate-work/scripts/verdict.py:80-82
- [13] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:72-74

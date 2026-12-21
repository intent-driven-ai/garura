# Feature: Plan which lenses run

Serves: bi-21, bi-22   ·   Stage: confirmed - 2026-12-21

## Intent
A script decides which lenses a run checks, from the quality bar and the person's choice, and names every lens it leaves out with why.

## Context
- Who: the product, a script, when the person types /validate-work [1].
- Depends on: none.
- Read first: bi-21, the capability's rules.
- Out of scope: running a lens.

## Expectation
- What the person sees and enters: nothing, or `--lens` with one or more of functional, performance, accessibility and security, and a running address [2] [3].
- When it is refused:
  - Validate the work > unknown lens
- What the product keeps: the lens plan, as DATA.md names it [1].
- What it sends: nothing.
- Rules:
  - With no lens named, the plan holds functional and each lens that the quality bar's enforced table has a row for; with lenses named, only those [1] [4] (proven by [5] [6]).
  - A row of the bar belongs to a lens by its words: a latency or a page load is performance, WCAG accessibility, a secret or a known weakness security [7].
  - Each lens not in the plan is named, with "it was not asked for" or "CONSTRAINTS.md sets no check for it", so the verdict can say nobody checked it [8].
- Acceptance criteria:
  - Given a quality bar with speed, accessibility and security rows, when the run is planned with no lens named, then all four lenses are planned [1] (proven by [5])
  - Given a bar with only a secret-scan row, when planned, then functional and security are planned [1] (proven by [9])
  - Given "--lens security", when planned, then only security is planned [1] [4] (proven by [6])
  - Must never: an unknown lens name is planned or ignored; the run stops and names the four lenses [2] (proven by [10])
  - Must never: a lens is left out of the plan with no reason named [8] (not proven by a test)
- Example: Priya, a tester, types /validate-work #42; the bar has only a dependency-scan row, so functional and security run.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:106-117
- [2] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:181-186
- [3] code: garura:core/components/commands/validate-work/SKILL.md:6
- [4] document: garura:core/components/commands/validate-work/reference/ice.md:46
- [5] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:64-66
- [6] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:73-75
- [7] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:55-62
- [8] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:166
- [9] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:68-71
- [10] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:77-82

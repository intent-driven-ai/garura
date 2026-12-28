# Feature: Go on past a stop that is turned off

Serves: bi-32   ·   Stage: confirmed - 2026-12-21

## Intent
With a command's stop off, the work goes on without a page or a yes, and nothing waits on a person's approval as if it had been given.

## Context
- Who: the product, for a command whose switch is off; the person reads its reply [1].
- Depends on: none.
- Read first: bi-32; fn-set-command-stop.
- Out of scope: the run check that closes the run (C19); the yes to risky work and an answer from the web or a model, which wait whatever the switch says (Q21).

## Expectation
- What the person sees and enters: nothing is asked; a command whose work a role hands in says "human.<command> is off, so nobody is asked. What no person approved stays proposed." [1]
- When it is refused:
  - Skip a stop > the switch is on
- What the product keeps: at the full evidence setting, the skip in the run, with the switch and when; at the lighter settings nothing [2] [3].
- What it sends: nothing.
- Rules:
  - Nothing is confirmed: what no person approved stays proposed [1] [4].
  - No page is written [3].
- Acceptance criteria:
  - Given the switch off and the summary evidence setting, when the run closes with no call for the stop, then it closes as done [3] (proven by [5])
  - Given the switch off and the full evidence setting, when nothing records the skip, then the stop is named as not answered nor skipped [2] (proven by [5])
  - Given the switch off, when the skip is recorded, then it is taken with no page [2] (proven by [6])
  - Must never: a part is confirmed by a skipped stop [4] (not proven by a test)
  - Must never: a skip is taken while the switch is on [2] (proven by [7])
- Example: a team turns /specify-product off; the model is written and checked, its pages stay proposed, and the reply says nobody was asked.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/handoff.py:1634-1635
- [2] code: garura:core/components/commands/_shared/run_check.py:1175-1187
- [3] code: garura:core/components/commands/_shared/run_check.py:41
- [4] code: garura:core/components/commands/specify-product/SKILL.md:119-120
- [5] test: garura:core/components/commands/_shared/test_settings.py:392-399
- [6] test: garura:core/components/commands/_shared/test_run_check.py:286-288
- [7] test: garura:core/components/commands/_shared/test_run_check.py:250-251

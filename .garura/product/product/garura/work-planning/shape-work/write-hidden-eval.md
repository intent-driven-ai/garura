# Feature: Write the hidden eval of each planned feature

Serves: bi-10   ·   Stage: confirmed - 2026-12-21

## Intent
Before any code exists, each planned feature gets an eval of its every line, written only from the feature pages and the design, so the work is judged by what was asked.

## Context
- Who: the eval engineer, after the plan passed its check and its review [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: running the eval, which a later command does.

## Expectation
- What the person sees and enters: the eval engineer's questions on the last page, never a scenario [1] [2].
- When it is refused:
  - Write the hidden eval > its check still fails
- What the product keeps: the hidden eval of a feature [3].
- What it sends: nothing.
- Rules:
  - Each line has a tagged scenario or an Untestable line with its reason; each scenario has a Then; each bracketed name is listed [3].
  - Each step is a sentence of the library copied beside the eval; with none copied, no step is checked: suspected defect D6 [3] [4].
  - The eval engineer gets the planned features' ids, never the plan [2] [5].
  - Off at light, risky features too, and the reply says so; at "must-never", only those lines need one [2] [3].
  - A later run only adds [3].
- Acceptance criteria:
  - Given a planned feature with no eval, when the check runs, then it fails [3] (proven by [6])
  - Given a line with no scenario and no Untestable line, when the check runs, then it fails [3] (proven by [7])
  - Given a step outside the library copied beside it, when the check runs, then it fails [3] (proven by [8])
  - Given the light depth, when the eval step starts, then no eval is written [2] (proven by [9])
  - Must never: an Untestable line without its reason [3] (proven by [10])
  - Must never: a changed page line fails the eval; it is named [3] (proven by [11])
- Example: the reminder's "Must never" line is Untestable until a text provider's test account exists.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:84-90
- [2] code: garura:core/components/commands/shape-work/scripts/hidden_eval.py:96-108
- [3] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:425-476
- [4] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:722-741
- [5] code: garura:core/components/commands/shape-work/scripts/hidden_eval.py:1-20
- [6] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:448-451
- [7] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:452-456
- [8] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:462-466
- [9] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:204-210
- [10] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:457-461
- [11] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:475-480

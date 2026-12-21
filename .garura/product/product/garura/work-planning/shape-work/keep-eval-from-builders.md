# Feature: Keep the eval from everyone who builds

Serves: bi-10   ·   Stage: confirmed - 2026-12-21

## Intent
The hidden eval sits outside the plan's folder and nothing in the plan points to it, and the planner, a reviewer and a builder are never given it, while its writer is never given the plan, so nobody builds to pass the checks.

## Context
- Who: the product, on its own, at each check and each brief [1] [2].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: catching a builder who reads the eval while building: the building capability's own.

## Expectation
- What the person sees and enters: nothing.
- When it is refused:
  - Shape the work > the plan still fails its check
- What the product keeps: the eval in the issue's evidence folder, apart from the plan [3].
- What it sends: nothing.
- Rules:
  - An eval file, a pointer to the eval folder or a scenario inside the plan's folder fails the check [3].
  - A brief that hands the eval to the planner or a reviewer, or the plan to the eval engineer, is refused [2].
  - No run record names an eval file [1].
- Acceptance criteria:
  - Given an eval file inside the plan's folder, when the check runs, then it fails [3] (proven by [4])
  - Given a plan that points to the eval, when the check runs, then it fails [3] (proven by [5])
  - Given a brief for the eval engineer that names the plan, when it is written, then it is refused [2] (proven by [6])
  - Must never: the delivery lead is given the eval [2] (proven by [6])
  - Must never: the plan's check reads the eval [3] (proven by [7])
- Example: a plan that says "see evidence/eval/fn-book.feature" fails, and the line is named.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:116-127
- [2] code: garura:core/components/commands/_shared/agent_limits.yaml:82-86
- [3] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:479-490
- [4] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:481-484
- [5] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:485-489
- [6] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:212-220
- [7] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:709-721

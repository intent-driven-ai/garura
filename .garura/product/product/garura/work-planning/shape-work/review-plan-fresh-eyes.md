# Feature: Review the plan with fresh eyes

Serves: bi-41   ·   Stage: proposed

## Intent
A reviewer who did not write the plan compares it with the product model, the design and the quality bar and names what is wrong, so a gap the check cannot see is found before any building starts.

## Context
- Who: a fresh-eyes reviewer, a new one each round; a new delivery lead fixes what it finds [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the hidden eval, which no reviewer sees.

## Expectation
- What the person sees and enters: nothing; the findings go to a new delivery lead [1].
- When it is refused: none.
- What the product keeps: the reviewer's findings, each with its file and line [2].
- What it sends: the findings, to one new delivery lead [1].
- Rules:
  - The reviewer looks for: a criterion no task covers; a task too big for one session or with more than three criteria; a task with no check, or a check that cannot fail; a dependency cycle, or a task before what it needs; a task that changes what no feature asks for; a tool to set up that no early task installs; what is said twice; a sentence nobody understands at first reading [2] [7].
  - Rounds follow the depth: none at light, one at standard, two at deep, unless the person's setting says otherwise; at "risky", one round of the risky features and what they touch [1] [3].
  - After the fixes, the plan's check runs again [1].
- Acceptance criteria:
  - Given the standard depth, when the plan is checked, then one reviewer reads it [1] (proven by [4])
  - Given the deep depth, when the plan is checked, then two reviewers read it, each new [1] (proven by [4])
  - Must never: the reviewer gets the hidden eval [1] (proven by [5] [6])
  - Must never: the reviewer gets what the delivery lead handed in, or a claim that the plan is done [1] (proven by [5])
- Example: the reviewer finds that the booking task's check only says "it works"; a new delivery lead names the test command instead.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/shape-work/SKILL.md:76-84
- [2] code: garura:core/components/commands/shape-work/reference/review-questions.md:1-7
- [3] document: garura:core/components/commands/shape-work/reference/ice.md:54
- [4] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:177-188
- [5] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:681-688
- [6] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:213-221
- [7] person: statement-2026-12-28.md:5

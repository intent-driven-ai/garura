# Feature: Write the failing tests first

Serves: bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
Before any code, a test writer apart from the builder writes one test for each line the task covers, and a check sees each fail.

## Context
- Who: the test writer, an agent on its own model; the product checks its tests [1] [2].
- Depends on: none.
- Read first: the capability's rules; the feature pages the task names.
- Out of scope: light, where one builder writes both; a set-up task.

## Expectation
- What the person sees and enters: nothing. The writer gets the task's feature pages, their capability pages, the design and the bar [3].
- When it is refused:
  - Check the tests fail > a line with no test
  - Check the tests fail > a test that passes
- What the product keeps: the red result: each covered line, its tests and their result, and the fingerprint of each test file [4].
- What it sends: nothing.
- Rules:
  - The build does not run at red: the code does not exist yet [4].
  - A test that errors counts only when its message shows the behaviour is missing, never a fault of its own [5].
  - What red refuses goes back to the writer once; then the run stops and asks [5].
  - Over three tests for each line is a warning, and the fan-out is cut once [4] [5] (proven by [6]).
- Acceptance criteria:
  - Given each covered line has a test that fails, when red is checked, then it passes [4] (proven by [7])
  - Given a test that passes before the code, when red is checked, then it fails and names the line [4] (proven by [8])
  - Given a covered line with no test, when red is checked, then it fails and names the line [4] (proven by [9])
  - Must never: a task ends with no red result on record [10] (proven by [11])
  - Must never: the test writer is given the hidden eval [12] (not proven by a test)
- Example: task 3 covers two lines of booking a visit; both new tests fail because booking does not exist yet; red passes.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:82-90
- [2] code: garura:core/config.yaml:151
- [3] code: garura:core/components/commands/build-work/SKILL.md:68-71
- [4] code: garura:core/components/commands/build-work/scripts/run_checks.py:15-43
- [5] code: garura:core/components/commands/build-work/SKILL.md:85-88
- [6] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:139-156
- [7] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:82-91
- [8] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:92-100
- [9] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:101-108
- [10] code: garura:core/components/commands/build-work/scripts/task_step.py:145-152
- [11] test: garura:core/components/commands/build-work/scripts/test_task_step.py:132-143
- [12] code: garura:core/components/commands/_shared/agent_limits.yaml:120-121

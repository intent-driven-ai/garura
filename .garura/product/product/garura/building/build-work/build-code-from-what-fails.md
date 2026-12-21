# Feature: Build the code from what still fails

Serves: bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
The builder writes the task's code in rounds, told only in plain words which lines still fail, until every test passes or the tries run out.

## Context
- Who: the builder, an agent on its own model [1] [2].
- Depends on: none.
- Read first: the capability's rules; Write the failing tests first.
- Out of scope: writing the tests; the tidy.

## Expectation
- What the person sees and enters: nothing, unless the tries run out [1]. The builder gets each line still failing, in the page's words, with the failure message stripped of paths and test words [3].
- When it is refused:
  - Check the code > the last try fails
  - Check the code > no test ran
  - Check the code > no test command
- What the product keeps: the green result: the tests run, failed and skipped, the build's result, the round and the tries [4].
- What it sends: nothing.
- Rules:
  - The builder never gets a test, its path, the test writer's answer or the hidden eval [1] [5].
  - Three tries, unless the project sets another number [6].
  - The test and build commands come from the design, never guessed; a design with none stops the check, though Q5 says a missing choice stops nothing (README) [7] [8].
  - A failing older test that names no line is named as a regression [3] (proven by [9]).
- Acceptance criteria:
  - Given every test of the task and the build pass, when green is checked, then it passes [4] (proven by [10])
  - Given the build breaks, when green is checked, then it fails [4] (proven by [11])
  - Given the last try still fails, when green is checked, then it says to stop and ask [4] (proven by [12])
  - Must never: the plain result holds test code or a test's path [3] (proven by [13])
  - Must never: a run where no test ran counts as a pass [4] (proven by [14])
- Example: after round one the builder reads that line 2 of booking a visit still fails; round two passes.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:92-98
- [2] code: garura:core/config.yaml:152
- [3] code: garura:core/components/commands/build-work/scripts/run_checks.py:51-54
- [4] code: garura:core/components/commands/build-work/scripts/run_checks.py:426-453
- [5] code: garura:core/components/commands/_shared/agent_limits.yaml:92-93
- [6] code: garura:core/config.yaml:162-163
- [7] code: garura:core/components/commands/build-work/scripts/run_checks.py:11-13
- [8] person: Q5
- [9] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:196-200
- [10] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:181-187
- [11] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:188-195
- [12] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:172-180
- [13] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:124-138
- [14] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:216-220

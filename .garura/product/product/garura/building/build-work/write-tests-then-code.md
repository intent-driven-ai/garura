# Feature: Write the failing tests first, then the code

Serves: bi-42   ·   Stage: confirmed - 2026-12-28

## Intent
Before any code, one test for each line the task covers is written and seen to fail; then the code is built in rounds until every test passes and is tidied, and no test changes after it failed, so the tests decide when a task is done [1].

## Context
- Who: the test writer, an agent on its own model, apart from the builder [2] [3]; the builder, an agent on its own model [4] [5], who writes both at light [6]; the product checks red and green [2]. For what is approved and not built: the team sets once for the project where the tests are written and run (R13) [7] [8].
- Depends on: none.
- Read first: bi-42; the capability's rules; the feature pages the task names.
- Out of scope: a set-up task; tidying code no task touched; which model each other part of the work runs on.

## Expectation
- What the person sees and enters:
  - Nothing, unless the tries run out, or a test stays red after the tidy [4] [9].
  - The test writer gets the task's feature pages, their capability pages, the design and the bar [10]. The builder gets each line still failing, in the page's words, with the failure message stripped of paths and test words [11].
  - R13, approved and not built yet: one setting of the project that names the model or service that writes and runs the tests [7] [8].
- When it is refused:
  - Check the tests fail > a line with no test
  - Check the tests fail > a test that passes
  - Check the code > the last try fails
  - Check the code > no test ran
  - Check the code > no test command
  - End the task > not green
  - End the task > a test changed
- What the product keeps:
  - The red result: each covered line, its tests and their result, and the fingerprint of each test file [12].
  - The green result, taken again after the tidy: the tests run, failed and skipped, the build's result, the round and the tries [13] [9] [14], and at light whether the tests are unchanged [15].
  - R13, approved and not built yet: the test service setting [7].
- What it sends: nothing. R13, approved and not built yet: the work of writing and running the tests, to the model or service the setting names [8] [16].
- Rules:

  **The tests, before any code**
  - The build does not run at red: the code does not exist yet [12].
  - A test that errors counts only when its message shows the behaviour is missing, never a fault of its own [17].
  - What red refuses goes back to the writer once; then the run stops and asks [17].
  - Over three tests for each line is a warning, and the fan-out is cut once [12] [17] (proven by [18]).

  **The code, in rounds**
  - The builder never gets a test, its path, the test writer's answer or the hidden eval [4] [19].
  - Three tries, unless the project sets another number [20].
  - The test and build commands come from the design, never guessed; a design with none stops the check, though Q5 says a missing choice stops nothing (README) [21] [22].
  - A failing older test that names no line is named as a regression [11] (proven by [23]).

  **One builder for both, at light**
  - One builder writes both where checks.test-writer is same: at light, unless the person set it; separate at standard and deep [24].
  - At light a risky task gets the standard value, so a separate writer [25].
  - No test writer starts [6] (proven by [26]).
  - The green check compares each test file with its fingerprint at red [15] (proven by [27]).

  **The tidy**
  - With a separate writer, the builder tidies with the last result and "tidy the code of this task without changing what it does", then green runs once more [9].
  - A tidy that turns a test red goes back once to be undone; still red, the run stops and asks [9].
  - With one builder, the tidy is part of its build [9].
  - The command that tidied code on its own was dropped; tidying is this step [28] [29].

  **Sending the tests to another service**
  - R13, approved and not built yet: Everything that can be turned on or off lives in the settings [30].
  - R13, approved and not built yet: The tests are run through a tool, never by an agent's judgment [31].
  - R13, approved and not built yet: The tests run on that model or service, apart from the model that builds the code [16].
- Acceptance criteria:

  **The tests, before any code**
  - Given each covered line has a test that fails, when red is checked, then it passes [12] (proven by [32])
  - Given a test that passes before the code, when red is checked, then it fails and names the line [12] (proven by [33])
  - Given a covered line with no test, when red is checked, then it fails and names the line [12] (proven by [34])
  - Must never: a task ends with no red result on record [35] (proven by [36])
  - Must never: the test writer is given the hidden eval [37] (not proven by a test)

  **The code, in rounds**
  - Given every test of the task and the build pass, when green is checked, then it passes [13] (proven by [38])
  - Given the build breaks, when green is checked, then it fails [13] (proven by [39])
  - Given the last try still fails, when green is checked, then it says to stop and ask [13] (proven by [40])
  - Must never: the plain result holds test code or a test's path [11] (proven by [41])
  - Must never: a run where no test ran counts as a pass [13] (proven by [42])

  **One builder for both, at light**
  - Given light, when a task is built, then one builder and no test writer start [6] (proven by [26])
  - Given a test changed after red, when green is checked, then it fails and names the file [15] (proven by [27])
  - Given a test changed after red, when the task ends, then nothing is committed [43] (proven by [44])
  - Must never: the code comes before the red result [6] (proven by [44])
  - Must never: a test is changed after it failed and the task still ends [43] (proven by [44])

  **The tidy**
  - Given the tests pass after the tidy, when green runs again, then it passes [9] (proven by [38])
  - Given the tidy turned a test red, when the task ends, then nothing is committed [45] (proven by [36])
  - Must never: the tidy changes a test at light [46] (proven by [27])
  - Must never: a task is committed with a test red after its tidy [45] (proven by [36])

  **Sending the tests to another service**
  - R13, approved and not built yet: Given the setting names another service, when a task's tests are written, then that service writes them [8] (not proven by a test)
  - R13, approved and not built yet: Given the setting names another service, when the tests are run, then they run there through a tool [16] [31] (not proven by a test)
  - Must never: R13, approved and not built yet: the model that builds the code writes the tests the setting sends elsewhere [8] (not proven by a test)
  - Must never: R13, approved and not built yet: a pass rests on an agent's word rather than the tool's run [31] (not proven by a test)
- Example: task 3 covers two lines of booking a visit, and both new tests fail because booking does not exist yet. After round one the builder reads that line 2 still fails; round two passes. The builder then joins two copies of the slot check into one, the tests still pass, and the task ends.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:9
- [2] code: garura:core/components/commands/build-work/SKILL.md:82-90
- [3] code: garura:core/config.yaml:190
- [4] code: garura:core/components/commands/build-work/SKILL.md:92-98
- [5] code: garura:core/config.yaml:191
- [6] code: garura:core/components/commands/build-work/SKILL.md:89-90
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:14
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-failing-tests/feature.md:11
- [9] code: garura:core/components/commands/build-work/SKILL.md:100-102
- [10] code: garura:core/components/commands/build-work/SKILL.md:68-71
- [11] code: garura:core/components/commands/build-work/scripts/run_checks.py:62-65
- [12] code: garura:core/components/commands/build-work/scripts/run_checks.py:15-43
- [13] code: garura:core/components/commands/build-work/scripts/run_checks.py:503-530
- [14] code: garura:core/components/commands/build-work/scripts/run_checks.py:503-519
- [15] code: garura:core/components/commands/build-work/scripts/run_checks.py:38-40
- [16] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-build-code-to-pass/feature.md:10
- [17] code: garura:core/components/commands/build-work/SKILL.md:85-88
- [18] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:139-156
- [19] code: garura:core/components/commands/_shared/agent_limits.yaml:98-99
- [20] code: garura:core/config.yaml:201-202
- [21] code: garura:core/components/commands/build-work/scripts/run_checks.py:11-13
- [22] person: Q5
- [23] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:267-271
- [24] code: garura:core/components/commands/_shared/settings.py:54
- [25] code: garura:core/components/commands/_shared/depth.py:12-14
- [26] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:70-88
- [27] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:109-123
- [28] document: garura:docs/adr/071-the-refactor-work-play-is-dropped-refactoring-is-the-tidy-step-of-build-work-and-fix-work.md:1
- [29] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:24-27
- [30] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:13
- [31] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:15
- [32] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:82-91
- [33] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:92-100
- [34] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:101-108
- [35] code: garura:core/components/commands/build-work/scripts/task_step.py:179-186
- [36] test: garura:core/components/commands/build-work/scripts/test_task_step.py:135-146
- [37] code: garura:core/components/commands/_shared/agent_limits.yaml:126-127
- [38] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:252-258
- [39] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:259-266
- [40] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:243-251
- [41] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:124-138
- [42] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:287-291
- [43] code: garura:core/components/commands/build-work/scripts/task_step.py:189-190
- [44] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:89-98
- [45] code: garura:core/components/commands/build-work/scripts/task_step.py:187-188
- [46] code: garura:core/components/commands/build-work/scripts/run_checks.py:515-518

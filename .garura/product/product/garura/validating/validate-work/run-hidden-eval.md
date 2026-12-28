# Feature: Check the features with the hidden eval

Serves: bi-46   ·   Stage: confirmed - 2026-12-28

## Intent
A script runs the hidden eval, which no builder saw, with no agent and no score, and it passes only when every scenario passes; what could not be run is listed and never counts as a pass, and with the hidden tests off the project's own tests run in its place [1] [2] [3] [4].

## Context
- Who: the product, a script; no agent runs the eval [2]. A test engineer, an agent started fresh for this one job, gives the names their values [5]. For what is approved and not built: a developer or a tech lead reads each new verdict [6], and a person decides on a pass that is not trusted [7].
- Depends on: Q10.
- Read first: bi-46; the capability's rules; Write the hidden eval of each planned feature.
- Out of scope: writing the eval or making a line testable, which /shape-work does; fixing what fails; what the other lenses check. For what is approved and not built: when each new run starts [8], and the checks that flag a build that read the eval [9].

## Expectation
- What the person sees and enters:
  - Nothing while it runs; the result reaches the verdict [2].
  - Under "Not checked: these criteria could not be run", each line's id and its reason [10].
  - With the hidden tests off: "the project's own tests, n passed", or the suite's last words when it fails [11] [12].
  - R30, approved and not built yet: a pass, or a pass with a flag that a person decides on [7].
  - R29, approved and not built yet: a new verdict for each run [6] [13].
- When it is refused:
  - Plan the lenses > no eval
  - Run the hidden eval > unreadable
  - Plan the lenses > no test command
  - Run the project's own tests > ran none
  - Run the project's own tests > cannot start
  - Run the project's own tests > too long
- What the product keeps:
  - The names map and the eval result, as DATA.md names them [14] [15]; in the eval result, each untestable line with its id and reason [3].
  - The result of the project's own tests, as DATA.md names it [4].
  - R30, approved and not built yet: the flag on a build that read the eval, as DATA.md names it [7].
  - R29, approved and not built yet: the verdicts of earlier QA runs, as DATA.md names them [6] [13].
- What it sends: R29, approved and not built yet: after the rounds the project allows, the next way back to a person, with each round's verdicts [6] [13].
- Rules:

  **The names the eval uses**
  - A script lists each name the eval uses with the line that says what it stands for, and no step and no expected result [16] (proven by [17] [18]).
  - The test engineer reads each value from the technical design, the README or the code's ways in; a name that sets something up gets the command that sets it up [19].
  - A name it leaves out fails the steps that use it; the command never fills in a value itself [5] (proven by [20]).

  **Running the eval**
  - Each step must match exactly one sentence of the step library of its file's kind of surface; one that matches none or several fails its scenario, and the steps after it never run [21] [22] (proven by [23] [24]).
  - The library is the copy kept beside the eval; else the script asks the context tool for it [25] (proven by [26] [27]).
  - Only the command line has a runner today; a scenario of another kind of surface fails, saying there is no runner [28] (proven by [29]).
  - Each scenario runs on a fresh copy of the project, without its history and the issues' folders [30] (proven by [31]).

  **What the eval could not run**
  - A scenario tagged untestable is listed and never run [3] (proven by [32]).
  - An untestable line with no scenario at all is listed too [33] (proven by [34]).
  - With no failure and one untestable line, the lens is incomplete, never pass [35] (proven by [32]).

  **The project's own tests, when the hidden tests are off**
  - They are planned when the hidden tests are off and the functional lens is in the plan, beside any other lens; a run where the person named only other lenses leaves them out [36] (proven by [37]) (Q10).
  - The command is the test command the technical design names; it runs once, on a fresh copy, for at most 30 minutes [4] [38].
  - A suite that ends well but says some failed is a fail; one that ran no test is incomplete [4] (proven by [39] [40]).
  - A failing suite fails the whole verdict [41] (proven by [42]).

  **A pass counts only when no build read the eval**
  - R30, approved and not built yet: Before a pass is called, it reads the check of what each build was given and the flag on each build session that read the eval [7].
  - R30, approved and not built yet: A pass on a build with a flag is a pass with a flag: it is not trusted, and a person decides on it [7] [43].
  - R30: Today nothing flags a build that read the eval [44].

  **Running the checks again as the product changes**
  - R29, approved and not built yet: Every scenario runs, every time, on the eval as it is now [6] [13].
  - R29, approved and not built yet: Each verdict is kept beside the earlier ones, never written over [13].
  - R29, approved and not built yet: The number of rounds is a project setting [13].
- Acceptance criteria:

  **The names the eval uses**
  - Given an eval that uses two names, when the names are listed, then each comes with what it stands for [16] (proven by [17])
  - Given a name with no value in the map, when the eval runs, then each scenario that uses it fails and names it [5] (proven by [20])
  - Must never: the test engineer is given a step or an expected result of the eval [16] (proven by [18])
  - Must never: the command writes a value of the map itself [5] (not proven by a test)

  **Running the eval**
  - Given every scenario passes, when the eval runs, then the lens passes [45] (proven by [46])
  - Given one scenario fails, when the eval runs, then the lens fails [45] (proven by [47])
  - Must never: a step outside the library is done another way [21] (proven by [23])
  - Must never: the project the person works in is changed by a scenario [30] (proven by [31])

  **What the eval could not run**
  - Given a scenario marked untestable, when the eval runs, then it is listed with its reason and no scenario counts as passed [3] (proven by [32])
  - Given an untestable line with no scenario, when the eval runs, then it is listed [33] (proven by [34])
  - Must never: an untestable line is counted as a pass [35] (proven by [32])
  - Must never: an untestable line is listed with no reason; one that gives none reads "no reason given" [33] (not proven by a test)

  **The project's own tests, when the hidden tests are off**
  - Given the hidden tests off and a test command, when planned, then the project's own tests are planned [36] (proven by [48])
  - Given a suite that says "2 failed, 10 passed" and ends with 0, when run, then it fails [4] (proven by [39])
  - Must never: the project's own tests are reported as the hidden check [49] [11] (proven by [50])
  - Must never: a number of passed tests is made up [51] (proven by [52])

  **A pass counts only when no build read the eval**
  - R30, approved and not built yet: Given every scenario passing on a build whose evidence holds a flag for a read of the eval, when the verdict is given, then it is a pass with a flag, not a pass [53] (not proven by a test)
  - Must never: R30, approved and not built yet: a pass is trusted on a build that was given or read the hidden eval [54] [43] (not proven by a test)

  **Running the checks again as the product changes**
  - R29, approved and not built yet: Given a fix made from a way back, when the eval runs again, then every scenario runs and a new verdict is kept beside the first [55] (not proven by a test)
  - R29, approved and not built yet: Given new work on a product whose other work passed, when the checks run again, then a scenario that passed before and fails now is named [55] (not proven by a test)
  - R29, approved and not built yet: Given the same failure after the rounds allowed, when the eval runs again, then the next way back goes to a person [55] (not proven by a test)
  - Must never: R29, approved and not built yet: a run changes, skips or leaves out a scenario to reach a pass [13] (not proven by a test)
- Example: the eval of #42 names [the booking command], which the test engineer maps from the design. One scenario asks to "open the page"; the command-line library has no such sentence, so it fails. The line "greets in the person's language" waits on a translation service and is listed with that reason. At light, #42's own suite runs instead, and the verdict reads "the project's own tests, 12 passed".

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:6
- [2] code: garura:core/components/commands/validate-work/SKILL.md:46-61
- [3] code: garura:core/components/commands/validate-work/scripts/run_eval.py:387-393
- [4] code: garura:core/components/commands/validate-work/scripts/own_tests.py:59-91
- [5] code: garura:core/components/commands/validate-work/SKILL.md:50-55
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-rerun-evals/feature.md:4-12
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:10
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-rerun-evals/feature.md:47-50
- [9] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:56
- [10] code: garura:core/components/commands/validate-work/scripts/verdict.py:168-171
- [11] code: garura:core/components/commands/validate-work/scripts/verdict.py:148-150
- [12] code: garura:core/components/commands/validate-work/scripts/verdict.py:178-180
- [13] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-rerun-evals/feature.md:30-35
- [14] code: garura:core/components/commands/validate-work/scripts/run_eval.py:10-13
- [15] code: garura:core/components/commands/validate-work/scripts/run_eval.py:435-436
- [16] code: garura:core/components/commands/validate-work/scripts/run_eval.py:439-449
- [17] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:231-238
- [18] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:267-275
- [19] code: garura:core/components/agents/test-engineer.md:76-81
- [20] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:176-181
- [21] code: garura:core/components/commands/validate-work/scripts/run_eval.py:149-156
- [22] code: garura:core/components/commands/validate-work/scripts/run_eval.py:278-299
- [23] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:166-174
- [24] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:279-285
- [25] code: garura:core/components/commands/validate-work/scripts/run_eval.py:340-352
- [26] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:250-254
- [27] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:256-265
- [28] code: garura:core/components/commands/validate-work/scripts/run_eval.py:268
- [29] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:183-188
- [30] code: garura:core/components/commands/validate-work/scripts/run_eval.py:302-316
- [31] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:219-224
- [32] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:190-198
- [33] code: garura:core/components/commands/validate-work/scripts/run_eval.py:416-423
- [34] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:200-205
- [35] code: garura:core/components/commands/validate-work/scripts/run_eval.py:427-428
- [36] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:118-137
- [37] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:202-211
- [38] code: garura:core/components/commands/validate-work/scripts/own_tests.py:116
- [39] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:51-52
- [40] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:58-60
- [41] code: garura:core/components/commands/validate-work/SKILL.md:63-66
- [42] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:170-185
- [43] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:37
- [44] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:19
- [45] code: garura:core/components/commands/validate-work/scripts/run_eval.py:424-430
- [46] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:141-145
- [47] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:147-152
- [48] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:223-236
- [49] document: garura:core/components/commands/validate-work/reference/ice.md:59
- [50] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:33-42
- [51] code: garura:core/components/commands/validate-work/scripts/own_tests.py:49-56
- [52] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:44-49
- [53] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:52
- [54] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/capability.md:8
- [55] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-rerun-evals/feature.md:41-44

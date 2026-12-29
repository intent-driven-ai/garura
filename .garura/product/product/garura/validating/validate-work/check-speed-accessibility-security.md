# Feature: Check speed, accessibility and security

Serves: bi-46   ·   Stage: confirmed - 2026-12-28

## Intent
Auditors who never saw the build check speed, accessibility and security, each alone and at once, against what the quality bar sets; a lens with nothing to check against is skipped and says why, so no number, tool or check is ever made up [1] [2] [3].

## Context
- Who: the product, a script, decides which lenses run when the person types /validate-work [4]; an auditor of speed, one of accessibility and one of security, each started fresh [5] [6] [5]. For what is approved and not built: a person who is not the builder, named by the product owner, walks the work [7] [8].
- Depends on: Q5.
- Read first: bi-46; the capability's rules; Set the quality bar; the screens of the product; the "Must never" lines of the feature pages.
- Out of scope: writing the quality bar, which /design-tech does, or the eval, which /shape-work does; the review of one change's lines (/review-work); the verdict. For what is approved and not built: setting up the testing environment [9]; user acceptance testing [10].

## Expectation
- What the person sees and enters:
  - Nothing to enter, or `--lens` with one or more of functional, performance, accessibility and security, and a running address, when there is one [11] [12].
  - In the verdict, each skipped lens with its reason [13].
  - R31, approved and not built yet: each figure under its load, a pass or a fail, and the conditions [14].
  - R32, approved and not built yet: for each step of a walk, a pass or a fail, the way it was walked and what they found [7].
- When it is refused:
  - Validate the work > unknown lens
  - Plan the lenses > no eval
  - Plan the lenses > no quality bar
  - Plan the lenses > no performance number
  - Plan the lenses > no usable row
  - Plan the lenses > no screen
  - Audit a lens > auditor stopped
- What the product keeps:
  - The lens plan, as DATA.md names it: each lens, each skipped lens with its reason, and each unusable row with what it lacks [4] [3].
  - Each auditor's answer, as DATA.md names it, with the time it was handed in [15] [16].
  - R31, approved and not built yet: a run under load, as DATA.md names it [14].
  - R32, approved and not built yet: a walk by a person, as DATA.md names it [7].
- What it sends: R31, approved and not built yet: the load, to the testing environment only [14] [17].
- Rules:

  **Which lenses run**
  - With no lens named, the plan holds functional and each lens that the quality bar's enforced table has a row for; with lenses named, only those [4] [18] (proven by [19] [20]).
  - A row of the bar belongs to a lens by its words: a latency or a page load is performance, WCAG accessibility, a secret or a known weakness security [21].
  - Each lens not in the plan is named, with "it was not asked for" or "CONSTRAINTS.md sets no check for it", so the verdict can say nobody checked it [22].

  **A lens that is skipped**
  - A speed row is used only when its rule holds a number and it names a command that measures it; a row without one is listed with "the row has no number" or "the row has no tool" [23] (proven by [24]).
  - Accessibility is skipped when the screens say the product has no screen [25] (proven by [26]).
  - Nothing stops the run: a missing bar, number, tool or eval only skips its lens [27] [28].

  **The auditors, apart from each other**
  - All auditors start in one message and are never woken again; the verdict waits for all of them [2].
  - Each is never given the eval, the issue's evidence, its other working files, its checkpoints, its review, another lens's findings or the builder's reasoning [29] [30] (proven by [31]).
  - Each asks the context for what its role must know and hands its work in itself; an auditor that handed nothing in stops the run from closing [32] [33] (proven by [34]).
  - An auditor that stopped leaves its lens incomplete, and the person is told why [16] (proven by [35]).

  **Speed**
  - It covers every kind of work: web pages, API responses, start-up and setup, and batch jobs [36] [37].
  - Each number is measured with its own command, at least three times when a run takes under a minute; it never installs a tool or guesses, and a check with no address or no tool is "not measured", with why [38].
  - The lens fails when a measured check is over its budget or a measured finding is Critical or High; it passes when one was measured and none failed; with nothing measured it is skipped [39] (proven by [40] [41] [42]).
  - A finding read from the code, not measured, never fails the lens [39] (proven by [41]).

  **Speed under load**
  - R31, approved and not built yet: The load comes only from the quality bar; a bar with no load gets none [14] [17].
  - R31, approved and not built yet: The environment is never resized; when it cannot carry the load, the number is "not measured", never worked out from a smaller load [14] [17].
  - R31, approved and not built yet: Each run records the load, how long it ran and the environment's size [14] [17].

  **Accessibility**
  - Deep mode, with a tool row of the bar or a running address; quick mode, reading the source, without [43] (proven by [44]).
  - It is given the screens, each flow with its states and its accessibility floor [45] [46].
  - Each violation maps to a WCAG 2.2 success criterion; what a screen reader announces is marked manual, never verified [47].
  - The lens fails on a Critical or High finding that is not manual and not potential impact; else it passes [48] (proven by [49]).

  **A walk by a person, with a keyboard alone and with a screen reader**
  - R32, approved and not built yet: What is checked comes from the quality bar and the surface's guideline; a tool's clean run never stands in for it [7] [8].
  - R32, approved and not built yet: The walk runs in the testing environment, and is recorded so a second person can walk the same steps [7] [8].
  - R32, approved and not built yet: With no person named, every part goes to the product owner [7].

  **Security**
  - With a running address it checks the running product; without, the code [50] (proven by [51]).
  - It runs the security tools the bar names, such as a dependency or secret scanner, when they are installed [52] (proven by [51]).
  - It is given the product model, for its "Must never" lines; one about stored data is a hard rule [45] [53].
  - It checks input, who may do what, data and secrets, dependencies and setup, outside services and, when present, AI features [53].
  - The lens fails on a Critical or High finding not marked potential impact; else it passes [54] (proven by [49]).
- Acceptance criteria:

  **Which lenses run**
  - Given a quality bar with speed, accessibility and security rows, when the run is planned with no lens named, then all four lenses are planned [4] (proven by [19])
  - Given a bar with only a secret-scan row, when planned, then functional and security are planned [4] (proven by [55])
  - Given "--lens security", when planned, then only security is planned [4] [18] (proven by [20])
  - Must never: an unknown lens name is planned or ignored; the run stops and names the four lenses [11] (proven by [56])
  - Must never: a lens is left out of the plan with no reason named [22] (not proven by a test)

  **A lens that is skipped**
  - Given a speed row with no number, when planned, then it is not used and says "the row has no number" [23] (proven by [24])
  - Given no quality bar and "--lens performance", when planned, then performance is skipped with the reason [3] (proven by [57])
  - Given a product with no screen, when planned, then accessibility is skipped with that reason [25] (proven by [26])
  - Must never: a lens with no usable number or tool runs on a number nobody set [23] (proven by [58])
  - Must never: a skipped lens gives no reason [59] [60] (proven by [61])

  **The auditors, apart from each other**
  - Given a plan with three auditors, when it is written, then no auditor's list of what it gets holds the eval or another lens's answer [29] (proven by [31])
  - Given an auditor that stopped, when the answers are read, then its lens is incomplete [16] (proven by [35])
  - Given an auditor that handed nothing in, when the run is checked, then it cannot close as done [32] [33] (proven by [34])
  - Must never: an auditor is given the hidden eval [30] (proven by [31])
  - Must never: an auditor sees another auditor's findings [30] (proven by [31])

  **Speed**
  - Given a measured p95 of 340 ms against a budget of 200 ms, when judged, then the lens fails and says both numbers [39] (proven by [40])
  - Given a start-up of 0.2 s against 0.5 s, when judged, then the lens passes [39] (proven by [42])
  - Must never: a number no tool measured appears as a measurement [59] [38] [39] (proven by [41])
  - Must never: a finding of "potential impact" fails the lens [39] (proven by [41])

  **Speed under load**
  - R31, approved and not built yet: Given a bar that names a page time for a number of people at once, when the test runs, then it puts that load on with test accounts and records the figure and the conditions [62] (not proven by a test)
  - R31, approved and not built yet: Given an environment too small for the load, when the test is planned, then the number is not measured, with its reason [62] (not proven by a test)
  - Must never: R31, approved and not built yet: load reaches production or a system the environment does not hold [17] (not proven by a test)

  **Accessibility**
  - Given a tool row in the bar, when planned, then the lens runs in deep mode [43] (proven by [44])
  - Given no tool and no address, when planned, then it runs in quick mode against WCAG 2.2 AA [43] (proven by [44])
  - Given a Critical finding marked manual, when judged, then the lens still passes [48] (proven by [49])
  - Must never: a finding the auditor could not confirm is reported as verified [47] (not proven by a test)
  - Must never: the lens runs on a product with no screen [25] (proven by [26])

  **A walk by a person, with a keyboard alone and with a screen reader**
  - R32, approved and not built yet: Given a step where the keyboard cannot leave a field, when the walk ends, then that part fails and the step is named [63] (not proven by a test)
  - R32, approved and not built yet: Given no person named to walk, when the run ends, then each part is "not walked", not passed [63] (not proven by a test)
  - Must never: R32, approved and not built yet: the builder walks its own work, or the walk's record reaches the builder [8] (not proven by a test)

  **Security**
  - Given an address, when planned, then the lens runs on the running product [50] (proven by [51])
  - Given a confirmed High finding, when judged, then the lens fails [54] (proven by [49])
  - Must never: the lens fails on a finding marked potential impact alone [54] (not proven by a test)
  - Must never: a missing test is reported as a security finding [64] (not proven by a test)
- Example: Priya, a tester, types /validate-work #42. The bar asks "--help in under 0.5 s"; the auditor runs the bar's command three times, gets 0.2 s, and speed passes. A booking page's required field has no label, which the accessibility auditor maps to WCAG 1.3.1 at Critical, so that lens fails. The security auditor stops because no address was given, and security reads incomplete.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:6
- [2] code: garura:core/components/commands/validate-work/SKILL.md:70-72
- [3] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:140-165
- [4] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:110-121
- [5] code: garura:core/components/commands/validate-work/SKILL.md:70-78
- [6] code: garura:core/components/commands/validate-work/SKILL.md:70-77
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/fn-walk-with-keyboard-and-screen-reader/feature.md:4-14
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/fn-walk-with-keyboard-and-screen-reader/feature.md:33-40
- [9] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/fn-test-under-load/feature.md:52-55
- [10] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/fn-walk-with-keyboard-and-screen-reader/feature.md:54-57
- [11] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:185-190
- [12] code: garura:core/components/commands/validate-work/SKILL.md:6
- [13] code: garura:core/components/commands/validate-work/scripts/verdict.py:160-162
- [14] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/fn-test-under-load/feature.md:4-13
- [15] code: garura:core/components/commands/validate-work/scripts/lens_run.py:59-64
- [16] code: garura:core/components/commands/validate-work/scripts/lens_run.py:67-84
- [17] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/fn-test-under-load/feature.md:33-39
- [18] document: garura:core/components/commands/validate-work/reference/ice.md:45
- [19] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:64-66
- [20] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:73-75
- [21] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:57-64
- [22] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:170
- [23] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:86-92
- [24] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:101-106
- [25] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:158-160
- [26] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:129-135
- [27] document: garura:core/components/commands/validate-work/reference/ice.md:46
- [28] person: Q5
- [29] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:119-120
- [30] code: garura:core/components/commands/validate-work/SKILL.md:83-85
- [31] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:153-165
- [32] document: garura:core/components/commands/validate-work/reference/ice.md:58
- [33] code: garura:core/components/commands/validate-work/reference/run.yaml:1-7
- [34] test: garura:core/components/commands/validate-work/scripts/test_run_manifest.py:37-50
- [35] test: garura:core/components/commands/validate-work/scripts/test_lens_run.py:67-74
- [36] document: garura:core/components/commands/validate-work/reference/ice.md:14
- [37] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:65-70
- [38] code: garura:core/components/agents/performance-auditor.md:40-62
- [39] code: garura:core/components/commands/validate-work/scripts/verdict.py:91-104
- [40] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:45-50
- [41] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:52-58
- [42] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:60-62
- [43] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:158-162
- [44] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:137-143
- [45] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:166-168
- [46] code: garura:core/components/agents/accessibility-auditor.md:20-27
- [47] code: garura:core/components/agents/accessibility-auditor.md:54-57
- [48] code: garura:core/components/commands/validate-work/scripts/verdict.py:105-107
- [49] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:64-70
- [50] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:163-165
- [51] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:145-149
- [52] code: garura:core/components/agents/security-auditor.md:53-54
- [53] code: garura:core/components/agents/security-auditor.md:38-51
- [54] code: garura:core/components/commands/validate-work/scripts/verdict.py:78-80
- [55] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:68-71
- [56] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:77-82
- [57] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:122-125
- [58] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:108-114
- [59] document: garura:core/components/commands/validate-work/reference/ice.md:22
- [60] code: garura:core/components/commands/validate-work/scripts/verdict.py:83-85
- [61] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:72-74
- [62] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/fn-test-under-load/feature.md:45-49
- [63] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/fn-walk-with-keyboard-and-screen-reader/feature.md:46-51
- [64] code: garura:core/components/agents/security-auditor.md:71-73

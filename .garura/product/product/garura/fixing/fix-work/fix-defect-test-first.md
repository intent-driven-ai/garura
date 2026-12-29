# Feature: Fix the defect with a test that fails first

Serves: bi-43   ·   Stage: confirmed - 2026-12-29

## Intent
Before any fix, a test shows the defect through the product's own interface and is frozen; a builder then changes only the scope's files until every check passes, and one commit holds the test and the fix, so the fix removes the cause and its proof lands with it [1].

## Context
- Who: the test writer, at standard and deep, who never learns the cause [2]; the builder, who never sees the tests [3], and who writes both at light [4]; the product runs every check and commits [5] [6]; for a risky fix the analyst, a fresh-eyes reviewer and the person [7]. For what is approved and not built: the team sets once for the project where the tests are written and run (R18) [8] [9].
- Depends on: A74, A75, A85, A91, Q52, Q58, Q59, Q61.
- Read first: bi-43; the capability's rules; Find the root cause of a defect; Approve the analysis on one page; DATA.md, The approach to risky work: when a yes counts.
- Out of scope: a plan's risky task; which model each other part of the fix runs on; pushing, review and merge.

## Expectation
- What the person sees and enters:
  - R94, approved and not built yet: the page with the analysis, as Approve the analysis on one page says [55].
  - R94: Today only a risky fix, or one in a project that turned the fix's own stop on, waits [7] [57]. For a risky fix, one page: cause, scope, approach, findings or that nobody looked; after a change, the old yes's date and what differs [10]; an explicit yes [7].
  - Of the test as it is written, and of the fix, nothing, unless the rounds run out [3].
  - At the end: what was wrong, how the test proves it, what changed, and that /merge-work comes next [11].
  - R18, approved and not built yet: the one test service setting a build of a task reads [8].
- When it is refused:
  - Check the test fails > passes
  - Check the test fails > did not run
  - Check the fix > outside scope
  - Check the fix > test changed
  - Check the fix > a test rewritten that the person did not read about
  - Check the fix > no yes
  - Check the fix > changed since the yes
  - Check the fix > tests fail
  - Commit the fix > a secret
  - Commit the fix > two commits
  - Commit the fix > no test
- What the product keeps:
  - The risky words, the approach to risky work [12].
  - The red result; each frozen test with its fingerprint [13] [14]; the green, scope, floor and suite results [5].
  - The commit of the fix; the tick of each open task whose title names the issue [6] [15].
- What it sends: nothing. R18, approved and not built yet: the work of writing and running a fix's tests, to the model or service the setting names [16] [9].
- Rules:

  **The yes to the analysis**
  - R94, approved and not built yet: When the fix waits, what the yes holds for and when it is asked again is as Approve the analysis on one page says [55] [58].
  - R94, approved and not built yet: A test that is there already is rewritten only when the analysis the person read says so and why [59].

  **A risky fix, before its test**
  - Risky words: from the report, builder's part, scope's files [12] (proven by [17]).
  - The doubt-check setting decides the looks [18]; off, only the fix's own stop asks [7] (Q52).
  - With it on, the page is the only stop, also with that stop off [7] (proven by [19]).

  **The test that shows the defect**
  - The test writer gets only its part, the feature page and its capability page [2].
  - R94: Today it corrects an existing test that expects the wrong result, also when nobody was told [20].
  - R94, approved and not built yet: It corrects such a test only when the analysis the person read names it. When it finds another one, it leaves that test as it is and says so; the analyst adds the test to the analysis, which is then a changed analysis and is shown again, before the test is rewritten [59] (A91).
  - No test collected, or an import, syntax or compile error, is no red [13] (proven by [21]).
  - The result holds no line of the test's output [13] (proven by [22]).
  - A miss goes back to the writer once; a second miss stops the run [23].

  **The fix, inside its scope**
  - The builder gets its part, the feature page and the design; never a test, its path, its command or a log [3].
  - The checks run in order: the defect's test, the scope, the floor guard unless it is off, then owed, and the full suite [24] (proven by [25] [26]).
  - At most fix-work.tries rounds, 3 by default; then it stops and asks, the last try left uncommitted [3] [27] (proven by [28]).
  - When all pass, the builder may tidy once, and the checks run again [5].
  - The task list may change only by a tick [29] (proven by [30]).

  **One builder for both, at light**
  - One builder writes both where checks.test-writer is same: at light, unless the person set it; separate at standard and deep [31].
  - A defect that touches something risky gets the standard values at light, so a separate writer [32].
  - No test writer starts [4] (proven by [33]).
  - The red check and the freeze come before the fix, and no test changes after the freeze [34].
  - A check that fails goes back to it, within the rounds [4].

  **The commit**
  - The subject is "fix(<area>): <what now works>"; the body opens with the cause in one sentence and says the test failed before the fix and passes after; then "Issue: #<n>", with no trailer [6] [15] (proven by [35]).
  - A file that looks like a secret stops the commit and is never printed [15] (proven by [36]).
  - The check wants one commit since the start, a fix naming the issue, at least one test and one scope file, and none left out [15] (proven by [37] [38]).
  - A note that names the issue is never ticked [15] (proven by [39]).

  **Sending the tests to another service**
  - R18, approved and not built yet: Everything that can be turned on or off lives in the settings [40].
  - R18, approved and not built yet: The tests are run through a tool, never by an agent's judgment [41].
  - R18, approved and not built yet: The tests that prove the defect are written there, apart from the model that fixes the code [9].
  - R18: Today a fix's test writer runs on a model the project names, never another service [42].
- Acceptance criteria:

  **A risky fix, before its test**
  - Given a report of a refund, when the analysis is checked, then it is risky [12] (proven by [17])
  - Given the check on, no yes, no reason the words mean no risk, when the fix is checked, then it is refused [43] (proven by [17])
  - Given deep, when doubted, then two new reviewers look [18] (proven by [19])
  - Given a yes that still counts, when a later run starts, then it says "You approved this on <date>" and writes the test [10]
  - Given the check off, when a risky fix is checked, then a yes given is recorded [10]; with none it passes [43]
  - Must never: the yes is recorded before the doubt [7] (proven by [19])
  - Must never: the second reviewer hears what the first found [18] (proven by [44])
  - Must never: a yes to another risk, or from another computer, counts [10]
  - Must never: a changed approach goes on or ends on the old yes, check on or off [10]

  **The test that shows the defect**
  - Given a test that fails on today's code, when checked, then the result is red [13] (proven by [45])
  - Given a test that passes today, when checked, then it is refused [13] (proven by [46])
  - Given an import error, when checked, then it did not run [13] (proven by [21])
  - Must never: the test writer gets the cause, the place or the scope [2] (proven by [47])
  - Must never: the builder sees a line of the test's output [13] (proven by [22])

  **The fix, inside its scope**
  - Given a fix inside its scope, when checked, then the scope passes [29] (proven by [48])
  - Given a file outside the scope changed, when checked, then it is refused [29] (proven by [49])
  - Given a run of zero tests, when checked, then it is no pass [50] (proven by [51])
  - Must never: the builder changes a test after it failed [29] (proven by [52])
  - Must never: the model, the design or the quality bar changes [29] (proven by [53])

  **One builder for both, at light**
  - Given light, when a defect is fixed, then the analyst and one builder start, and no test writer [4] (proven by [33])
  - Given a test changed after the freeze, when checked, then it is refused [54] (proven by [52])
  - Given a risky defect at light, when the settings are decided, then the test writer is separate [32] (not proven by a test)
  - Must never: the fix comes before the red result [34] (not proven by a test)
  - Must never: a test writer starts where checks.test-writer is same [4] (proven by [33])

  **The commit**
  - Given the test and the fix in one commit, when checked, then it passes [15] (proven by [37])
  - Given the fix alone, when checked, then it is refused [15] (proven by [38])
  - Given the task "Fix the double discount (#12)", when the fix of #12 commits, then that task is ticked [15] (proven by [39])
  - Must never: the test and the fix go in two commits [15] (proven by [38])
  - Must never: a file that looks like a secret is committed [15] (proven by [36])

  **Sending the tests to another service**
  - R18, approved and not built yet: Given the setting names another service, when a fix's tests are written, then that service writes them [8] [9] (not proven by a test)
  - R18, approved and not built yet: Given the setting names another service, when a fix's tests are run, then they run there through a tool [16] [41] (not proven by a test)
  - Must never: R18, approved and not built yet: a fix reads a test setting of its own, apart from the one a build reads [8] (not proven by a test)
  - Must never: R18, approved and not built yet: a pass rests on an agent's word rather than the tool's run [41] (not proven by a test)

  **The yes to the analysis**
  - R94, approved and not built yet: Given default settings and a fix with nothing risky in it, when its analysis is there, then no test is written and nothing is fixed before the yes [55] (not proven by a test)
  - R94, approved and not built yet: Given a fix that rewrites a test the analysis did not name, when it is checked, then it is refused [59] (not proven by a test)
  - R94, approved and not built yet: Given a test that expects the wrong result and that the analysis does not name, when the test writer finds it, then the test stays as it is until the changed analysis was shown again [59] (A91) (not proven by a test)
  - Must never: R94, approved and not built yet: the builder learns from the page which tests will be written [56] (not proven by a test)
- Example: the test enters SAVE5 twice on a 50.00 basket and expects 45.00; today it gets 40.00, so it is red, and it is frozen. The builder makes each code count once, and the test and the suite pass. "fix(checkout): take each code off once" holds the test and the discounts file, and ends "Issue: #12".

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:10
- [2] code: garura:core/components/commands/fix-work/SKILL.md:84-86
- [3] code: garura:core/components/commands/fix-work/SKILL.md:93-99
- [4] code: garura:core/components/commands/fix-work/SKILL.md:79-82
- [5] code: garura:core/components/commands/fix-work/SKILL.md:101-113
- [6] code: garura:core/components/commands/fix-work/SKILL.md:115-123
- [7] code: garura:core/components/commands/fix-work/SKILL.md:69-75
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:15
- [9] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-write-defect-tests/feature.md:11
- [10] person: statement-2026-12-25-approved-risk.md:6-23
- [11] code: garura:core/components/commands/fix-work/SKILL.md:144
- [12] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:11-14
- [13] code: garura:core/components/commands/fix-work/scripts/run_tests.py:9-27
- [14] code: garura:core/components/commands/fix-work/scripts/check_scope.py:12-13
- [15] code: garura:core/components/commands/fix-work/scripts/fix_run.py:27-40
- [16] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-fix-defect-code/feature.md:10
- [17] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:294-345
- [18] code: garura:core/components/commands/_shared/doubt.py:9-21
- [19] test: garura:core/components/commands/fix-work/scripts/test_run_manifest.py:160-182
- [20] code: garura:core/components/commands/fix-work/reference/test-request.md:2-3
- [21] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:440-445
- [22] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:446-454
- [23] code: garura:core/components/commands/fix-work/SKILL.md:88-91
- [24] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/commands/fix-work/SKILL.md:103-113
- [25] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:455-460
- [26] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:581-592
- [27] code: garura:core/components/commands/fix-work/scripts/fix_run.py:202-211
- [28] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:641-649
- [29] code: garura:core/components/commands/fix-work/scripts/check_scope.py:15-21
- [30] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:557-562
- [31] code: garura:core/config.yaml:105-107
- [32] code: garura:core/components/commands/_shared/depth.py:12-19
- [33] test: garura:core/components/commands/fix-work/scripts/test_run_manifest.py:32-41
- [34] code: garura:core/components/commands/fix-work/reference/build-request.md:1-5
- [35] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:691-709
- [36] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:710-716
- [37] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:670-679
- [38] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:717-728
- [39] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:659-669
- [40] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:14
- [41] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:92
- [42] code: garura:core/components/commands/fix-work/SKILL.md:22-25
- [43] code: garura:core/components/commands/fix-work/scripts/check_scope.py:28-30
- [44] test: garura:core/components/commands/_shared/test_doubt.py:108-119
- [45] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:428-433
- [46] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:434-439
- [47] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:744-750
- [48] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:504-513
- [49] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:514-522
- [50] code: garura:core/components/commands/fix-work/scripts/run_tests.py:57-64
- [51] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:487-491
- [52] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:540-549
- [53] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:531-539
- [54] code: garura:core/components/commands/fix-work/scripts/check_scope.py:106-116
- [55] person: statement-2026-12-29.md:19
- [56] person: statement-2026-12-29.md:22
- [57] code: garura:core/config.yaml:162
- [58] person: statement-2026-12-29.md:18
- [59] person: statement-2026-12-29.md:23

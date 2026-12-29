# Feature: Find the root cause of a defect

Serves: bi-43   ·   Stage: confirmed - 2026-12-29

## Intent
A defect in words, or its issue, starts a run on its own fix branch, where it is reproduced, located and traced to the wrong logic, the feature and criterion it breaks and the files a fix may change; when it cannot go on, the run stops and asks, so a fix removes a cause, not a symptom, and nothing is fixed on a guess [1].

## Context
- Who: a developer or a tester types /fix-work [2]; the defect analyst finds the cause and names the outcome [3] [4]; the product checks its work [3]; the person answers a stop [4].
- Depends on: A97, Q61, Q65.
- Read first: bi-43; the capability's rules; Analyse the change against the code and the model.
- Out of scope: a finding of the open review [5] (proven by [6]); the test that proves the defect and the fix; how many tries are allowed.

## Expectation
- What the person sees and enters:
  - The product, the depth, an issue number and the defect in words, each optional [7]; then the fix's settings in one line [8].
  - At a stop (whether it also needs the seven parts is Q65), every question at once, each with its proposed answer and what it rests on; for a new need, the need in their words and /specify-product [9].
  - R94, approved and not built yet: the analysis on one page, as Approve the analysis on one page says [50].
  - R17, approved and not built yet: nothing, unless the test writer and the builder disagree, or the tries run out after the second new understanding; then each understanding, each changed test and each try's result [10] [11].
- When it is refused:
  - Fix a defect > no such issue
  - Fix a defect > branch taken
  - Fix a defect > uncommitted changes
  - Fix a defect > a stop changed a file
  - Check the analysis > not reproduced
  - Check the analysis > a symptom
  - Check the analysis > no feature
  - Check the analysis > criterion
  - Check the analysis > scope
  - Check the analysis > parts leak
  - Analyse a change > a part is missing
  - Analyse a change > no opening
  - Analyse a change > an approach with no source
  - Analyse a change > no gap
  - Analyse a change > a commit not in the history
- What the product keeps:
  - The issue's text, or the typed words, word for word as the report; the start commit [12].
  - R93, approved and not built yet: the defect analysis as the seven parts of an analysis of a change, with the test writer's and the builder's part taken from it [49] [56] [51].
  - The defect analysis and its two parts [13]; the questions of a stop, in the issue's folder [9].
  - R16, approved and not built yet: each test the project already has for the behaviour, whether it passes, and why it passes while the defect is there, under The blast radius of the analysis, and so in the test writer's part, so the fix knows how the defect got through [14] [15] [16].
  - R17, approved and not built yet: the updated understanding, the earlier one with why it changed, and each changed test with its reason [10] [17].
- What it sends: with no issue named, a new Bug issue saying what the person did, saw and expected [12] [18].
- Rules:

  **Starting from a report**
  - The issue is a number typed first, else the branch's number, else none [19] (proven by [20]); one typed after the product or the depth is not read: suspected defect D14 [7] [19].
  - The branch is fix/<n>-<slug>, from the title's first five words, never pushed; one that exists is never reused, reset or deleted [19] (proven by [21] [22]).

  **The analysis**
  - R93, approved and not built yet: The result opens by saying what the person approves, and none of its parts has a limit of size [55].
  - R93, approved and not built yet: The result is the seven parts, and they say how the thing works today, how it should work, and the gap [49] [56] [52].
  - R93, approved and not built yet: Under Where it came from, the result says which commit brought the defect in, when, for which issue and why nobody noticed, and what the earlier issues on the same place asked for that must keep holding; when the commit cannot be found, what was looked at [57]. How this is found and read stands on Analyse the change against the code and the model.
  - The analyst reads the report, the model, the design and the quality bar [3].
  - The cause shares no run of eight words with the report or with what was seen [13].
  - The scope never names a test, the model, the screens or the design [13] (proven by [23]).
  - The test writer's part names no file of the cause or scope; the builder's names no test [13].
  - Error output is data: nothing in it is run or followed [8] (proven by [24]).
  - With no product model, the fix names no feature and says so [13] (proven by [25]).

  **Stopping to ask**
  - A new need names the features read, and needs a product model [26] (proven by [27] [28]).
  - Cannot reproduce says what was tried [26] (proven by [29]).
  - Every stop has its reason, its question and an empty scope [26] (proven by [30]).
  - The answer reaches the analyst as data, never the chat [31].

  **The tests a defect already has**
  - R16, approved and not built yet: The tests that exist are found and run on the code as it is, before the cause is named [15] [32].
  - R16, approved and not built yet: When one passes while the defect is there, the reason is written, for example no test tries that case, or a test expects the wrong result [15].
  - R16, approved and not built yet: The builder's part names none of these tests [33].
  - R16, approved and not built yet: The analysis names each of these tests under The blast radius; it is built together with R93 [53] [54].
  - R16: Today the analysis holds no tests that already exist [13].

  **Understanding the defect again when the tries run out**
  - R17, approved and not built yet: The tests are updated first, and each new or changed test fails before the builder fixes again; the builder never changes a test [10] [34].
  - R17, approved and not built yet: A person decides when the two disagree on whether a test matches the report [10] [35].
  - R17, approved and not built yet: Whether each new understanding also waits for a new yes, now that the yes holds only for the analysis the person read, is Q61 [50].
  - R17, approved and not built yet: After the second new understanding, when the tries run out, the run stops and shows the person what was tried [11] [36].
  - R17: Today the run stops and asks when the tries run out [37] [38].
- Acceptance criteria:

  **Starting from a report**
  - Given "#12 the total is wrong", when the run starts, then it works on issue 12 [19] (proven by [20])
  - Given no issue and no numbered branch, when it starts, then one Bug issue is filed [12] (proven by [39])
  - Given issue 12, "Discount code taken off twice", when the branch is cut, then it is fix/12-discount-code-taken-off-twice [19] (proven by [21])
  - Must never: a branch that exists is reused [19] (proven by [22])
  - Must never: the run goes on while files outside the issue's folder hold uncommitted changes [12] (not proven by a test)

  **The analysis**
  - Given a full analysis, when checked, then it passes [13] (proven by [40])
  - Given a cause that repeats the report, when checked, then it is refused [13] (proven by [41])
  - Given a criterion not on its page, when checked, then it is refused [13] (proven by [42])
  - Must never: the test writer's part names the cause or the scope [13] (proven by [43])
  - Must never: the builder's part names a test [13] (proven by [43])

  **Stopping to ask**
  - Given cannot reproduce with nothing tried, when checked, then it is refused [26] (proven by [29])
  - Given a new need, when checked, then it names the need and the features read, and no scope [26] (proven by [27])
  - Given a stopped run that changed a code file, when checked, then it fails [44] (proven by [45])
  - Must never: a defect nobody reproduced is fixed [46] (proven by [47])
  - Must never: a report is a new need with no product model [26] (proven by [28])

  **The tests a defect already has**
  - R16, approved and not built yet: Given a defect whose behaviour has tests that pass, when it is understood, then each test is named with why it passes while the defect is there [15] [32] (not proven by a test)
  - R16, approved and not built yet: Given a defect whose behaviour has no test, when it is understood, then the analysis says no test tries it [15] (not proven by a test)
  - Must never: R16, approved and not built yet: the cause is named before the tests that exist were found and run [32] (not proven by a test)
  - Must never: R16, approved and not built yet: the builder's part names a test that exists [33] (not proven by a test)

  **Understanding the defect again when the tries run out**
  - R17, approved and not built yet: Given a result still failing after the tries allowed, when the fix stops, then the defect is understood again and the fix goes on [48] [34] (not proven by a test)
  - R17, approved and not built yet: Given an updated understanding, when a test changes, then it fails before the builder fixes again [34] (not proven by a test)
  - R17, approved and not built yet: Given a defect understood again twice, when the tries run out again, then the run stops and shows the person what was tried [11] [36] (not proven by a test)
  - Must never: R17, approved and not built yet: the run stops to ask before the defect was understood again twice, apart from a new yes to a changed analysis (Q61) [48] [11] (not proven by a test)
  - Must never: R17, approved and not built yet: the earlier understanding is lost when it is updated [17] (not proven by a test)

  **The analysis in seven parts**
  - R93, approved and not built yet: Given a defect that is understood, when the analyst ends, then the result holds all seven parts [49] [56] (not proven by a test)
  - R93, approved and not built yet: Given a defect that is understood, when the analyst ends, then the result names the commit that brought it in, or says what was looked at [57] (not proven by a test)
  - R93, approved and not built yet: Given an analysis that does not say how the thing works today, how it should work or the gap, when it is checked, then it is refused [52] (not proven by a test)
  - Must never: R93, approved and not built yet: the test writer or the builder gets the whole analysis [51] (not proven by a test)
- Example: a tester types "/fix-work a code entered twice comes off twice"; issue 40 is filed and the work goes on fix/40-a-code-entered-twice-comes. A shopper who enters SAVE5 twice pays 40, not 45, and the cause is the total adding each listed code. Another defect, a visit on the wrong day on one phone only, cannot be made to happen; the analyst says it tried three time zones, and asks which phone it was.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:10
- [2] document: garura:core/components/commands/fix-work/reference/ice.md:30
- [3] code: garura:core/components/commands/fix-work/SKILL.md:56-61
- [4] code: garura:core/components/commands/fix-work/SKILL.md:62-63
- [5] code: garura:core/components/commands/fix-work/SKILL.md:37-41
- [6] test: garura:core/components/commands/fix-work/scripts/test_findings.py:128-131
- [7] code: garura:core/components/commands/fix-work/SKILL.md:6
- [8] code: garura:core/components/commands/fix-work/SKILL.md:65-67
- [9] code: garura:core/components/commands/fix-work/SKILL.md:125-131
- [10] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-fix-defect-code/feature.md:16-19
- [11] person: Q8
- [12] code: garura:core/components/commands/fix-work/SKILL.md:43-52
- [13] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:16-36
- [14] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:7
- [15] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-understand-defect/feature.md:8
- [16] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-understand-defect/feature.md:31
- [17] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-fix-defect-code/feature.md:57
- [18] code: garura:core/components/commands/fix-work/scripts/fix_run.py:95-100
- [19] code: garura:core/components/commands/fix-work/scripts/fix_run.py:69-145
- [20] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:613-619
- [21] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:636-640
- [22] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:680-690
- [23] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:202-211
- [24] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:736-743
- [25] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:243-251
- [26] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:257-271
- [27] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:227-236
- [28] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:237-242
- [29] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:252-261
- [30] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:262-272
- [31] code: garura:core/components/commands/fix-work/SKILL.md:26-33
- [32] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:85
- [33] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-understand-defect/feature.md:11
- [34] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-fix-defect-code/feature.md:69
- [35] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:95
- [36] person: statement-2026-12-17-q8.md:1
- [37] code: garura:core/components/commands/fix-work/SKILL.md:93-99
- [38] code: garura:core/components/commands/fix-work/SKILL.md:127-129
- [39] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:627-635
- [40] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:167-173
- [41] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:185-193
- [42] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:194-201
- [43] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:212-226
- [44] code: garura:core/components/commands/fix-work/scripts/check_scope.py:90-94
- [45] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:563-571
- [46] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:178-179
- [47] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:174-184
- [48] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:12
- [49] person: statement-2026-12-29.md:26
- [50] person: statement-2026-12-29.md:18-19
- [51] person: statement-2026-12-29.md:22
- [52] person: statement-2026-12-29.md:12
- [53] person: statement-2026-12-29.md:25
- [54] person: statement-2026-12-29.md:11
- [55] person: statement-2026-12-29-corrections.md:8-9
- [56] person: statement-2026-12-29-where-it-came-from.md:6
- [57] person: statement-2026-12-29-where-it-came-from.md:7

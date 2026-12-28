# Feature: Review the work with agents who did not write it, and give one verdict by rule

Serves: bi-44   ·   Stage: confirmed - 2026-12-28

## Intent
Agents who did not write the change each read it on their own, from the change, the feature pages and the design alone, and one written rule turns their findings into one verdict, posted once for each commit, so the same findings always give the same verdict [1].

## Context
- Who: a developer or a tech lead types /review-work, and again after a fix [2]; a code reviewer, a security auditor and a coverage reviewer, each a new agent that did not write the change [3]; the product hands them their input, scans, joins their findings and decides and posts by a script, never the command or a reviewer [4] [5] [6] [7].
- Depends on: A61.
- Read first: bi-44; the capability's rules; Open the work's one pull request; Show the findings to a person for their review; Check the work against the quality bar, in building.
- Out of scope: fixing a finding, writing a missing test and putting the bar back, which /fix-work does; merging, which is /merge-work, a person's act; the tests inside the code, which the build runs [8].

## Expectation
- What the person sees and enters:
  - Nothing until the verdict [3], but the feature pages the index lacks and the count of install files not reviewed [4].
  - "Review: approved", or "Review: changes requested" with why, then the must-fix findings, the weakened bar, the criteria with no test, the ones a person let the work go on with, then the Optional and the Nit, worst first [9].
  - One line for each problem, with its other places and "found by" each reviewer [10]. Under "The quality bar was weakened", each place and the move it made [11]. A finding made Optional says why: "Not a must-fix: ..." [12]. Under "Worth a look", each rule whose matches no reviewer reported, at most ten, and a count of the ones the reviewers dismissed [13].
  - In a second review, "Since the last review": what is fixed, not fixed and new, by id [14].
  - The last line of the comment says who read the change, and what nobody looked at, such as the promised criteria at light, when no task is risky [15] [16].
  - The comment on the pull request, ending "This review never merges the change; a person merges it."; the reply gives the verdict, the worst problem first, and the pull request's address [17] [2].
  - R91, recommended and approved: for a fix with no plan, they type /review-work, with or without the issue, and get the request's address and verdict [18].
  - R19, approved and not built yet: each standard's result, with how and where it was checked, or why it was not [19].
  - R20, approved and not built yet: a finding a person must decide: what is wrong, where, what it leads to and its label [20].
  - R21, approved and not built yet: each standard that passed before and fails now, named [21].
- When it is refused:
  - Review the work > no issue
  - Review the work > not clean
  - Review the work > nothing ahead
  - Review the work > on the base
  - Check the models > same
  - Check the models > second
  - Hand over the change > empty
  - Hand over the change > nothing new
  - Hand over the change > no patterns
  - Decide the verdict > missing
  - Decide the verdict > earlier
  - Decide the verdict > label
  - Decide the verdict > guard
  - Decide the verdict > stopped
  - Post the verdict > posted
  - Post the verdict > host refused
  - Keep the records > a secret
- What the product keeps:
  - What a reviewer receives: the diff with no commit message, the files it touches, the feature pages its criteria name with their capability pages, the design and the quality bar when there, and the criteria [22].
  - The scan's matches, grouped by rule, each with its severity and places [23]; the guard's answer, as in building [24].
  - Each reviewer's report: its findings, each with a label, a place, what is wrong and the fix; for the coverage reviewer, each criterion and whether a test covers it; for the scan's matches, whether each is real [25] [26].
  - Each finding of the review: its id, label, place, what is wrong, the fix, its other places and its finders [27] [10].
  - The verdict, its reasons, the counts of each label, the must-fix ids, the criteria with no test, and the commit and depth it was given at [28]. For each commit posted for, the pull request, the depth and when; the last verdict's findings [29].
  - For a second review, the last verdict's commit, depth, findings and criteria, read from its comment on the pull request, else from the run's status [30] (proven by [31]).
  - R19, approved and not built yet: a check of the whole built work, as DATA.md names it [19]. R20, approved and not built yet: for each finding, where it went, in the verdict [32]. R21, approved and not built yet: each verdict beside the earlier ones, never written over [21].
- What it sends:
  - The comment, through the host's own way of commenting, or into the project's file of the pull request when there is no host [29] (proven by [33] [34]).
  - R91, recommended and approved: the pull request of a fix with no plan. Title: what the fix's commit says now works, with the issue's id where it means something [35]. Text: from its commits and the broken promise [18].
  - R20, approved and not built yet: each finding, to the one who can fix it [36].
- Rules:

  **What each reviewer may see**
  - Of Garura's own folder, only the product model, the screens' sources and the technical design are reviewed, so a change to the project's own settings of Garura reaches no reviewer: suspected defect D15 [22] [37] (proven by [38]).
  - Each reviewer asks the context tool for its standards, those the capability's rules list [39] [40].
  - A path that names an eval folder, a run record, a reviewer's findings, the self-review or the pull request's text is refused [22] (proven by [41] [42]).
  - At light, the reviewers added for risky tasks get only those tasks' files and criteria; when the plan names none of their files, they get every file [22] (proven by [43]).

  **A script's look at the change: places worth a look, and a weakened bar**
  - The patterns come from the context tool; when no tier holds them nothing is scanned, and that is an error, never a clean scan [23] (proven by [44]).
  - Pattern rules on words apply only to code, tests and settings; prose matches only a rule aimed at documents [45].
  - Lock, generated, minified and vendored files, decision records and run records get no match [45] (proven by [46]).
  - A match of the lowest severity is left out, and so is a lesser match on a file's path alone [23] (proven by [47]).
  - A match counts only when a reviewer reports the same place, with that reviewer's label [13] (proven by [48]).
  - The moves are: a lowered threshold, an easier test, a silenced checker, unfinished work, and a new exception to the quality bar [11] (proven by [49]).
  - Each hit is Required, and joins a reviewer's finding about the same lowered bar or the same deleted tests [11] [50] (proven by [51]).
  - With the quality guard set off the guard does not run, and the comment says nobody looked and it stays owed [52] [53] (proven by [54]).

  **How many reviewers read it**
  - The number of reviewers is 1 at light (the code reviewer), 3 at standard (with a security auditor and a coverage reviewer), 4 at deep (with a second code reviewer on a third model, whose own verdict is named); a value a person set wins [55] [56] (proven by [57] [58]).
  - At light, a task that touches sign-in, permissions, secrets, money, deletion, or health or identity records gets the security auditor and the coverage reviewer, who read that task alone [59] [60] (proven by [61]).
  - How hard each reviewer thinks follows the depth: low, medium, high [55].
  - The reviewers run on the reviewer's model, never the builder's; the second reviewer's model is neither [62] (proven by [63] [64]).

  **The reviewers, each on its own**
  - The code reviewer and the coverage reviewer label a finding Critical, Required, Optional or Nit; the security auditor's Critical stays Critical, High becomes Required, Medium Optional and Low Nit [26] (proven by [65]).
  - Of the standards the capability lists, today the code reviewer judges engineering, security and performance against the design, and nobody accessibility [66] [67].
  - Each reviewer hands its findings in itself, as one thin form, which a script turns into its report [25] (proven by [68]).
  - A reviewer that handed in nothing is started once more, new; then its report stays missing [3].

  **From the findings to one verdict**
  - Two findings are one problem when they name the same file, lines at most 10 apart or one names no line, and their words overlap once common words are dropped; a place named in the words counts [27] (proven by [69] [70] [71]).
  - Two problems one reviewer lists apart are never joined [27] (proven by [72] [73]).
  - The joined finding keeps the worst label and the words of its worst member [27].
  - A promised criterion is one the tasks of this review cover; it is covered only when the coverage reviewer says so [74] [75].
  - A criterion no test covers, that no reviewer wrote about, becomes its own Required finding: "no test would fail if this stopped being true" [76] (proven by [77]).
  - A failing or broken test suite is a defect, not a weak test [78] (proven by [79]).
  - Changes are requested when a Critical or Required finding, a weakened bar or a criterion with no test stands and no person has let the work go on with it; else it is approved [80] (proven by [81] [82]).
  - Each finding gets an id, F1, F2, that means the same finding in every later review of the pull request [83] (proven by [84]).
  - With changes requested, each must-fix finding offers two ways on: fix it with /fix-work, or let the work go on and give a reason [85] (proven by [86]).

  **Posting it**
  - A rerun on the same commit posts nothing, unless it went deeper than the one posted [29] (proven by [87] [88]).
  - A post that failed is not remembered [29] (proven by [89]).
  - Then the run's records alone are committed, "docs(runs): review-work run for #<n>", and the branch pushed, never with force [90] (proven by [91]).

  **A second review**
  - The reviewers get the last must-fix findings that no person let the work go on with, those not to raise again, the lines changed since, and the criteria an earlier finding names or that are new [30] (proven by [92]).
  - An earlier finding is fixed only when every reviewer who answered says so, the guard no longer finds it, or its criterion now has a test; with no answer it is not fixed [93] (proven by [94] [95] [96]).
  - A new finding on unchanged lines is Optional, marked missed last time, unless it is Critical [93] (proven by [97]).
  - A review deeper than the last, or a rewritten history, reads the whole change again and says so; every finding keeps its id [30] (proven by [98]).

  **A fix that has no plan (R91, recommended and approved)**
  - It holds in one folder too [18].
  - What this page and Open the work's one pull request say holds, except where they ask for a plan or task list (A61).
  - The request closes or names the issue as any request does [35] (A61).
  - The broken promise is the feature and criterion the analysis of /fix-work names [35] (A61).
  - Reviewers get it, with its page, as the one criterion claimed; the coverage reviewer and missing-test rule use it [35] (A61).
  - They get the defect as reported beside it, not in its place [35] (A61).
  - With no product model or named criterion, the request leaves the promise out and only the reported defect counts [35] (A61).

  **The whole built work against its standards**
  - R19, approved and not built yet: It checks engineering standards, security, performance, accessibility on the web, the architecture and rest of the technical design, and maintainability, as the project's context sets them; reliability only where its pass bar names a code check [99] [39].
  - R19, approved and not built yet: It checks that the decision records and documents the work needs are there and complete [100].
  - R19, approved and not built yet: A tool runs each check a standard names; an agent judges only the rest [101].
  - R19: Today nothing checks the whole built work [102].

  **Each finding to whoever can fix it**
  - R20, approved and not built yet: A finding for the builder names what is wrong, where by file and line, and what must be true again; never the check, its rule, its id or its tool [103].
  - R20, approved and not built yet: A finding about a test never goes to the builder, who never sees a test [104].
  - R20, approved and not built yet: A finding that needs judgment the builder does not hold, or one in doubt, goes to a person [104] [105].
  - R20: Today the findings are posted on the pull request as one comment, and nothing sends them by who can fix them [106].

  **The whole work again as the product changes**
  - R21, approved and not built yet: The whole work is checked once, when every task is finished, never after each task, because checking after each task slows the work [107].
  - R21, approved and not built yet: It is checked again when more work is finished, when a standard changes by its owner's update, and when an approved decision raises a level [108] [109].
  - R21, approved and not built yet: Each run answers every standard as it is now [21].
  - R21: Today the review starts only when every task of the task list is ticked, or the person names a part [110].
- Acceptance criteria:

  **What each reviewer may see**
  - Given a change, when handed over, then each reviewer gets the diff, the touched files, the pages and the design [22] (proven by [111])
  - Given a criterion whose feature the index lacks, when handed over, then that feature is named as missing [22] (proven by [112])
  - Must never: a reviewer gets the hidden eval, a run record or the plan [22] (proven by [41])
  - Must never: a reviewer gets another reviewer's findings [22] (proven by [42])

  **A script's look at the change: places worth a look, and a weakened bar**
  - Given a match no reviewer reported, when the verdict is decided, then it is listed under "Worth a look" and blocks nothing [13] (proven by [47])
  - Given a match a reviewer dismissed, when the comment is written, then it is only counted [13] (proven by [113])
  - Must never: a match alone changes the verdict [13] (proven by [47])
  - Must never: two runs on the same change give different matches [45] (not proven by a test)
  - Given a change that silences a checker, when the verdict is decided, then changes are requested [50] (proven by [114])
  - Given the quality guard off, when the comment is written, then it says nobody looked for a weakened bar [53] (proven by [54])
  - Must never: a guard that could not run is read as clean [50] (proven by [115])
  - Must never: the work goes on past a weakened bar with no day that ends it [116] (proven by [117])

  **How many reviewers read it**
  - Given light, when the verdict is decided, then only the code reviewer's report is needed and the comment says no one compared each promised behaviour with a test [15] (proven by [118])
  - Given deep, when the verdict is decided, then the second reviewer's report is needed [56] (proven by [58])
  - Must never: the reviewers run on the builder's model [62] (proven by [63])
  - Must never: a reviewer is woken again; a later review starts new ones [119] (not proven by a test)

  **The reviewers, each on its own**
  - Given three forms handed in, when read, then each becomes its reviewer's report and the verdict is decided by rule [25] (proven by [68])
  - Given a reviewer that stopped, when read, then there is no verdict and it is named [25] (proven by [120])
  - Must never: a form of an earlier review is read as this one's [25] (proven by [120] [121])
  - Must never: a reviewer gets the self-review, the pull request's text, a commit message or another's answer [3] (proven by [122])

  **From the findings to one verdict**
  - Given two reviewers reporting the same problem, when merged, then it is one finding naming both [27] (proven by [69])
  - Given the same words 11 lines apart, when merged, then they stay two [27] (proven by [123])
  - Must never: two problems one reviewer listed apart lose an id [27] (proven by [72])
  - Must never: the same words in two files are joined [27] (proven by [124])
  - Given a test finding that names no criterion, when weighed, then it is Optional [12] (proven by [125])
  - Given a test finding for a promised criterion no test covers, when weighed, then it is Required [12] (proven by [126])
  - Given a criterion the coverage reviewer calls covered, when weighed, then its test finding is Optional [12] (proven by [127])
  - Must never: a defect whose words mention tests is made Optional [78] (proven by [79])
  - Must never: a coverage finding with no criterion blocks the merge, even when called Critical [12] (proven by [128])
  - Given clean reports, when decided, then the verdict is approve [80] (proven by [81])
  - Given one Required finding, when decided, then changes are requested [80] (proven by [82])
  - Given findings of every label, when written, then they show worst first [9] (proven by [129])
  - Must never: a verdict is given while a reviewer's report is missing [83] (proven by [130])
  - Must never: the verdict is written or changed by hand [6] (not proven by a test)

  **Posting it**
  - Given a verdict, when posted, then one comment is on the pull request [29] (proven by [87])
  - Given a deeper review of the same commit, when posted, then it is posted too [29] (proven by [88])
  - Must never: the same commit gets two comments at one depth [29] (proven by [87])
  - Must never: the review merges, approves or closes the pull request [131] (proven by [132])

  **A second review**
  - Given every earlier finding fixed, when reviewed again, then it approves [93] (proven by [133])
  - Given a finding no reviewer answered, when reviewed again, then it is not fixed [93] (proven by [95])
  - Must never: a finding that a person let the work go on with is raised again [93] (proven by [134])
  - Must never: an earlier finding reported again counts as new [93] (proven by [135])

  **A fix that has no plan (R91, recommended and approved)**
  - Given a committed fix with no plan, when /review-work runs, then its request opens and gets a verdict [18] (not proven by a test)
  - Given that fix, then the request's text says what the commits say and names the broken promise [18] (not proven by a test)
  - Given a fix that leaves the defect in place, when reviewed, then a finding says so [18] (not proven by a test)
  - Given a broken criterion no test covers, when reviewed, then a must-fix finding says so [35] (A61) (not proven by a test)
  - Must never: a fix is refused for having no plan or task list [18] (not proven by a test)
  - Must never: a reviewer of such a fix gets a commit message or the request's text [3] (not proven by a test)

  **The whole built work against its standards**
  - R19, approved and not built yet: Given a piece of work whose tasks are all built, when it is checked, then each standard has a result or a reason it was not checked [99] [136] (not proven by a test)
  - R19, approved and not built yet: Given five changes that each kept a size limit and together break it, when the whole work is checked, then the break is a finding [137] (not proven by a test)
  - R19, approved and not built yet: Given a hard-to-undo choice with no decision record, when the whole work is checked, then the missing record is a finding [100] (not proven by a test)
  - Must never: R19, approved and not built yet: a standard no check measured counts as a pass [136] (not proven by a test)
  - Must never: R19, approved and not built yet: the builder of the work checks it [137] (not proven by a test)

  **Each finding to whoever can fix it**
  - R20, approved and not built yet: Given a finding the builder can fix alone, when it is sent, then it goes to the developer with what is wrong, where and the way back [36] [103] (not proven by a test)
  - R20, approved and not built yet: Given a finding about a test, when it is sent, then it goes to the test writer [36] (not proven by a test)
  - R20, approved and not built yet: Given a finding that needs a person's judgment, when it is sent, then it goes to a person [36] [104] (not proven by a test)
  - Must never: R20, approved and not built yet: a finding about a test goes to the builder [104] (not proven by a test)
  - Must never: R20, approved and not built yet: a finding names the check, its rule, its id or its tool to the builder [103] (not proven by a test)

  **The whole work again as the product changes**
  - R21, approved and not built yet: Given every task of the work finished, when the review runs, then the whole work is checked once [107] (not proven by a test)
  - R21, approved and not built yet: Given a standard that changed, when the whole work is checked again, then each standard that passed before and fails now is named [108] [21] (not proven by a test)
  - R21, approved and not built yet: Given an approved decision that raises the maintainability level, when the work is checked again, then it is checked against the new level [109] (not proven by a test)
  - Must never: R21, approved and not built yet: the whole work is checked again after each task [107] (not proven by a test)
  - Must never: R21, approved and not built yet: an earlier verdict is written over [21] (not proven by a test)
- Example: the code reviewer and the security auditor both report the unchecked owner at refunds.py line 40; the comment shows one Required finding found by both, F1, and "changes requested: 1 problem must be fixed". Commit 3f2a1b9c of #42 gets that one comment. After a fix, the second review says F1 fixed and nothing new, and approves.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:11
- [2] code: garura:core/components/commands/review-work/SKILL.md:131-134
- [3] code: garura:core/components/commands/review-work/SKILL.md:73-87
- [4] code: garura:core/components/commands/review-work/SKILL.md:56-63
- [5] code: garura:core/components/commands/review-work/SKILL.md:66-68
- [6] code: garura:core/components/commands/review-work/SKILL.md:99-103
- [7] code: garura:core/components/commands/review-work/SKILL.md:112-115
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:12
- [9] code: garura:core/components/commands/review-work/scripts/merge_findings.py:644-694
- [10] code: garura:core/components/commands/review-work/scripts/merge_findings.py:589-605
- [11] code: garura:core/components/commands/review-work/scripts/merge_findings.py:102-104
- [12] code: garura:core/components/commands/review-work/scripts/merge_findings.py:205-221
- [13] code: garura:core/components/commands/review-work/scripts/merge_findings.py:46-48
- [14] code: garura:core/components/commands/review-work/scripts/merge_findings.py:629-641
- [15] code: garura:core/components/commands/review-work/scripts/merge_findings.py:612-626
- [16] code: garura:core/components/commands/review-work/scripts/merge_findings.py:612-620
- [17] code: garura:core/components/commands/review-work/scripts/merge_findings.py:708-709
- [18] person: statement-2026-12-25-what-the-reviews-settled.md:23-24
- [19] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-check-whole-built-work/feature.md:29
- [20] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:11
- [21] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:11
- [22] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:12-62
- [23] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:43-48
- [24] code: garura:core/components/commands/_shared/floor_guard.py:30-37
- [25] code: garura:core/components/commands/review-work/scripts/review_run.py:13-17
- [26] code: garura:core/components/commands/review-work/scripts/merge_findings.py:24-34
- [27] code: garura:core/components/commands/review-work/scripts/merge_findings.py:38-44
- [28] code: garura:core/components/commands/review-work/scripts/merge_findings.py:813-816
- [29] code: garura:core/components/commands/review-work/scripts/merge_findings.py:66-69
- [30] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:24-36
- [31] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:248-255
- [32] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:39
- [33] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:593-600
- [34] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:601-615
- [35] document: clarifications-2026-12-25.md:7-12
- [36] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:9
- [37] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:89-92
- [38] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:238-247
- [39] person: statement-2026-12-17-c7.md:1
- [40] code: garura:core/components/commands/review-work/SKILL.md:83-84
- [41] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:79-91
- [42] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:92-102
- [43] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:108-173
- [44] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:299-311
- [45] code: garura:core/components/commands/review-work/scripts/scan_taxonomy.py:5-24
- [46] test: garura:core/components/commands/review-work/scripts/test_scan_taxonomy.py:204-224
- [47] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:188-198
- [48] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:199-208
- [49] test: garura:core/components/commands/_shared/test_floor_guard.py:62-147
- [50] code: garura:core/components/commands/review-work/scripts/merge_findings.py:284-292
- [51] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:521-538
- [52] code: garura:core/components/commands/review-work/SKILL.md:69-71
- [53] code: garura:core/components/commands/_shared/review_record.py:40-41
- [54] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:115-127
- [55] code: garura:core/config.yaml:97-103
- [56] code: garura:core/components/commands/review-work/scripts/merge_findings.py:18-23
- [57] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:128-134
- [58] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:135-148
- [59] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:38-41
- [60] code: garura:core/config.yaml:74-76
- [61] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:105-114
- [62] code: garura:core/components/commands/review-work/scripts/merge_findings.py:15-16
- [63] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:563-572
- [64] test: garura:core/components/commands/review-work/scripts/test_review_run.py:82-89
- [65] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:163-172
- [66] code: garura:core/components/agents/code-reviewer.md:22-26
- [67] code: garura:core/components/agents/code-reviewer.md:51-63
- [68] test: garura:core/components/commands/review-work/scripts/test_review_run.py:71-81
- [69] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:404-417
- [70] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:478-487
- [71] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:512-520
- [72] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:454-467
- [73] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:468-477
- [74] code: garura:core/components/commands/review-work/scripts/merge_findings.py:49-51
- [75] code: garura:core/components/commands/review-work/scripts/merge_findings.py:295-302
- [76] code: garura:core/components/commands/review-work/scripts/merge_findings.py:469-472
- [77] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:180-187
- [78] code: garura:core/components/commands/review-work/scripts/merge_findings.py:195-202
- [79] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:256-263
- [80] code: garura:core/components/commands/review-work/scripts/merge_findings.py:475-487
- [81] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:149-155
- [82] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:156-162
- [83] code: garura:core/components/commands/review-work/scripts/merge_findings.py:59-64
- [84] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:380-388
- [85] code: garura:core/components/commands/review-work/scripts/merge_findings.py:676-685
- [86] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:372-379
- [87] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:573-585
- [88] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:586-592
- [89] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:616-621
- [90] code: garura:core/components/commands/review-work/scripts/review_run.py:21-23
- [91] test: garura:core/components/commands/review-work/scripts/test_review_run.py:209-225
- [92] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:174-190
- [93] code: garura:core/components/commands/review-work/scripts/merge_findings.py:52-57
- [94] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:284-293
- [95] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:298-302
- [96] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:339-361
- [97] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:303-313
- [98] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:204-219
- [99] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:7
- [100] person: statement-2026-12-17-c7.md:3
- [101] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-check-whole-built-work/feature.md:8
- [102] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:33
- [103] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:12
- [104] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:16-20
- [105] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:22
- [106] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:29
- [107] person: statement-2026-12-17-c7.md:5
- [108] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:10
- [109] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:5-10
- [110] code: garura:core/components/commands/review-work/SKILL.md:3
- [111] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:67-78
- [112] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:103-107
- [113] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:209-215
- [114] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:173-179
- [115] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:553-557
- [116] code: garura:core/components/commands/_shared/accept_findings.py:102-107
- [117] test: garura:core/components/commands/_shared/test_accept_findings.py:110-118
- [118] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:74-82
- [119] code: garura:core/components/commands/review-work/SKILL.md:75-76
- [120] test: garura:core/components/commands/review-work/scripts/test_review_run.py:90-107
- [121] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:83-104
- [122] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:79-102
- [123] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:496-503
- [124] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:504-511
- [125] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:225-230
- [126] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:231-239
- [127] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:240-248
- [128] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:249-255
- [129] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:389-396
- [130] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:546-552
- [131] history: garura:a6d0b21f:core/components/commands/review-work/SKILL.md:146-150
- [132] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:622-631
- [133] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:294-297
- [134] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:362-371
- [135] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:333-338
- [136] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-check-whole-built-work/feature.md:10
- [137] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-check-whole-built-work/feature.md:4-6

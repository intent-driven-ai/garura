# Feature: Give one verdict, say what failed, and show it to a person for their review

Serves: bi-46   ·   Stage: confirmed - 2026-12-28

## Intent
One script turns each lens's result into one verdict that says what was checked, what was not and what failed, so the same results always give the same verdict; it is shown to a person for their review and posted as one comment where the work is discussed [1] [2] [3].

## Context
- Who: the product, a script, gives and posts the verdict, never the command [3] [4]; a tester, a tech lead or a developer reviews it at the terminal where they typed the command [5] [6]. For what is approved and not built: a developer or the product owner gets each way back [7].
- Depends on: none.
- Read first: bi-46; the capability's rules; Check the features with the hidden eval; Check speed, accessibility and security.
- Out of scope: what each lens checks; changing the verdict, which is the script's; merging or closing anything; the fix itself (/fix-work); the issue's own folder, where the run writes its records. For what is approved and not built: writing the eval and its ways back [8].

## Expectation
- What the person sees and enters:
  - Not delivered yet: every verdict is shown to a person for their review before it is posted. Today /validate-work does not stop for a person by default; the page shows only where the project turned the stop on [2] [9] [10].
  - One page, whole [11], written by script and checked before it is shown exactly as it is: what they approve, each lens with its verdict and reason, what was checked and not, every question still open in full, and links to the comment and the verdict [12] [13]. They type their reply.
  - The comment: the overall verdict in the heading, a table of each lens, its verdict and why [14]; under it "Checked:" and "Not checked:" lines, each lens in words, such as "speed and size", with its reason [15] [16].
  - For each failed scenario, its ids, its page line, "step n of m", what the step does and what was seen; each auditor's findings worst first, with where, what, the fix and the evidence [17] [18].
  - When nothing could be posted, the verdict in the reply and the reason [4] [19]. When a file changed during the run, each file that did [20].
  - A reply in plain words: what was checked and whether it passed, what was not and why, what failed, and the next step, /fix-work #n for each failure or else /learn-work [21].
  - R28, approved and not built yet: what the product does wrong and the way back, in plain words; in the verdict, where each went [7] [22].
- When it is refused:
  - Give the verdict > no answer
  - Approve the verdict > not a plain yes
  - Post the verdict > host silent
  - Post the verdict > nowhere
  - Post the verdict > refused
  - Close the run > a file changed
  - Close the run > a secret
  - Close the run > run check fails
- What the product keeps:
  - The QA verdict, as DATA.md names it [23]; what was checked and what was not, in it and in the issue's status, so the sign-off finds them with no run record [24] (proven by [25]).
  - The approval of a QA verdict, when one was asked, at every setting [26] [27].
  - Where it was posted, or why it was not, in the run's working files [4].
  - The commit and the state of the tree at the start, to compare at the end [28]; the record of a QA run, as DATA.md names it [29].
  - R28, approved and not built yet: the way back of a QA failure, as DATA.md names it [22].
- What it sends:
  - One comment, on the open pull request of the branch, else on the filed issue [4].
  - R28, approved and not built yet: each way back, to the developer or to the product owner [7] [30].
- Rules:

  **The verdict, by one rule**
  - Overall it fails when any lens fails; else it is incomplete when a lens is incomplete, or when the functional lens was planned and skipped; else it passes when any lens passed; else it is skipped [31] (proven by [32]).
  - A functional lens a person turned off is not waited for [31] (proven by [33]).
  - A result older than this run's plan is no result of this run [34] (proven by [35]).
  - An accessibility or security lens is judged on its findings alone: the areas its auditor says it did not check reach neither the verdict nor the comment, suspected defect D16 [36] [37].

  **What was checked and what was not**
  - Not checked lists each lens skipped or incomplete, and each lens not in the plan [15] (proven by [38]).
  - When something was not checked, a passing heading says "pass, for what was checked" [16] (proven by [38]).
  - Where only the "Must never" lines ran, Checked says so [15] (proven by [39]).
  - With the hidden tests off, the reply says that first [21].

  **What failed**
  - What was seen is said; the value the eval expected is never said [40] (proven by [41] [42]).
  - A step that was not run, because it is outside the library or has no runner, asks for a person, not /fix-work [17] (proven by [43]).
  - The comment says "run /fix-work #n" for each failed criterion, each failing test of the project's own suite and each Critical or High finding, then /validate-work again [44] (proven by [42]).

  **A way back for each failure**
  - R28, approved and not built yet: Only the way back kept beside the eval is read, never the line it guards [7] [30].
  - R28, approved and not built yet: The way back is guidance, never code, and it decides who gets it [30].
  - R28, approved and not built yet: A failed criterion with no way back sends its own line, with what the product did instead [7] [30].
  - R28, approved and not built yet: After the work was accepted, a failure goes to the defect fix [7] [30].
  - R28: Today each failure points to /fix-work by its criterion id [44].

  **The person's review**
  - The stop is off unless the project turns it on; off, nothing is asked and the skipped stop is recorded [10] [45] (proven by [46]).
  - "Sounds good" or "whatever you think" is not a yes; "yes", "approve", "go ahead" or "post it" is [47] [5] (proven by [48]).
  - Every verdict is shown to a person for their review [2]; as a default this is not delivered yet [9].

  **The one comment**
  - The comment is the script's text, never rewritten [49].
  - It goes through the project's tracker, GitHub or GitLab, by the same verbs as every command [50] (proven by [51] [52]).
  - When the host does not say whether a pull request is open, nothing is posted [4] (proven by [53]).

  **The work stays as it was found**
  - At the end, the commit and every file outside the issue's folder must be as at the start [20].
  - A change found is never undone by hand; the run names it and stops [20].
  - The eval and the project's own tests run on fresh copies, never in the project [54] [55] (proven by [56] [57]).
  - An auditor writes a tool's output only to a folder outside the project [58].

  **What the run keeps on record**
  - Evidence off: no record; summary: one short record, with no limit of words [59], that holds the overall verdict and what was not checked, and one check [60]; full: a status after each step and a full record [60] [27].
  - A run that skipped a step, or whose agent was given what it must never see, closes as incomplete and says what is missing [61] [62] (proven by [63] [64]).
  - On the issue's branch, the records are committed alone in one commit; on the base, nothing is committed and the reply says so [65] (proven by [66]).
- Acceptance criteria:

  **The verdict, by one rule**
  - Given a passing eval and a High security finding, when judged, then security fails and so does the whole [31] (proven by [67])
  - Given the functional lens incomplete and security passing, when judged, then the whole is incomplete [31] (proven by [32])
  - Given an answer that cannot be read, when judged, then its lens is incomplete [68] (proven by [69])
  - Must never: the whole reads pass while a lens failed [31] (proven by [32])
  - Must never: a result from an earlier run decides this one [34] (proven by [35])

  **What was checked and what was not**
  - Given the hidden tests off and speed not set, when the comment is written, then Not checked names both with their reasons [15] (proven by [38])
  - Given every planned lens checked, when the comment is written, then no Not checked line shows [15] (proven by [38])
  - Must never: a pass reads as a full pass while a lens was left out [16] (proven by [38])

  **What failed**
  - Given a failed scenario, when the comment is written, then it names its criterion id, its page line and its failed step, and points to /fix-work [17] (proven by [42])
  - Given a step outside the library, when the comment is written, then it asks for a person and does not point to /fix-work [17] (proven by [43])
  - Must never: the comment holds the eval's expected value [40] (proven by [42])
  - Must never: a failure is reported without its criterion id and its failed step [70] [17] (proven by [41])

  **A way back for each failure**
  - R28, approved and not built yet: Given a failure the builder can fix alone, when it is sent back, then the developer gets the symptom and the way back [71] (not proven by a test)
  - R28, approved and not built yet: Given a failure a person must decide, when it is sent back, then it goes to the product owner, not the developer [71] (not proven by a test)
  - Must never: R28, approved and not built yet: what goes back names the check, the scenario or the line it guards [7] [30] (not proven by a test)

  **The person's review**
  - Given the stop on and the reply "Yes, post it.", when posted, then the comment goes up and the stop reads asked [47] (proven by [46])
  - Given the stop on and the reply "sounds good", when posted, then nothing is posted [47] (proven by [48])
  - Given a verdict, when the page is written, then it passes the page check [12] (proven by [72])
  - Must never: the verdict is posted while the stop is on and the person has not said yes [73] [74] (proven by [48])
  - Must never: the page is written or reworded by the command [12] (not proven by a test)

  **The one comment**
  - Given an open pull request for the branch, when posted, then one comment goes on it and nothing else is sent [4] (proven by [51])
  - Given merged work on the base, when posted, then the comment goes on the issue [4] (proven by [52])
  - Given no pull request and no filed issue, when posted, then nothing is posted and the reason is given [4] (proven by [75])
  - Must never: a second comment is posted for one verdict [76] [4] (proven by [51])
  - Must never: the comment is posted when the host gave no answer about the pull request [4] (proven by [53])

  **The work stays as it was found**
  - Given a scenario that writes a file, when the eval runs, then the project holds no new file [54] (proven by [56])
  - Given the project's own suite writes a file, when it runs, then the project is as it was [55] (proven by [57])
  - Must never: a run ends as done after a file of the code, the eval, the model, the screens or the design changed [77] [20] (not proven by a test)
  - Must never: the run undoes a change it found [20] (not proven by a test)

  **What the run keeps on record**
  - Given a full run, when it is recorded, then the record holds the overall verdict, each lens and where the verdict went [29] (proven by [78])
  - Given a run on the base, when kept, then nothing is committed [65] (proven by [66])
  - Must never: the records are committed with a file that looks like a secret [65] (not proven by a test)
  - Must never: a commit of the records holds anything outside the issue's evidence [65] (proven by [66])
- Example: functional passes, speed is skipped for want of a number and security passes, so #42 reads "pass, for what was checked". On another issue fn-book/criterion-2, "A booked slot is no longer offered to others", failed at step 3 of 4, and the comment says to run /fix-work #43. That team has turned the stop on: Sam, a tech lead, reads the page, types "yes", and the comment goes up.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:6
- [2] person: statement-2026-12-28-features-8-to-13.md:7
- [3] code: garura:core/components/commands/validate-work/SKILL.md:91-99
- [4] code: garura:core/components/commands/validate-work/scripts/verdict.py:280-307
- [5] code: garura:core/components/commands/validate-work/SKILL.md:103-108
- [6] document: garura:core/components/commands/validate-work/reference/ice.md:30-31
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:4-10
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:49-53
- [9] person: statement-2026-12-28-features-8-to-13.md:8
- [10] code: garura:core/config.yaml:166
- [11] person: statement-2026-12-28.md:2
- [12] code: garura:core/components/commands/validate-work/scripts/lens_run.py:87-103
- [13] document: garura:core/components/commands/validate-work/reference/ice.md:56
- [14] code: garura:core/components/commands/validate-work/scripts/verdict.py:159-161
- [15] code: garura:core/components/commands/validate-work/scripts/verdict.py:141-151
- [16] code: garura:core/components/commands/validate-work/scripts/verdict.py:156-162
- [17] code: garura:core/components/commands/validate-work/scripts/verdict.py:122-131
- [18] code: garura:core/components/commands/validate-work/scripts/verdict.py:134-138
- [19] code: garura:core/components/commands/validate-work/SKILL.md:111-112
- [20] code: garura:core/components/commands/validate-work/SKILL.md:116-117
- [21] code: garura:core/components/commands/validate-work/SKILL.md:129-131
- [22] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:24-25
- [23] code: garura:core/components/commands/validate-work/scripts/verdict.py:224-229
- [24] code: garura:core/components/commands/validate-work/scripts/verdict.py:270-277
- [25] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:198-204
- [26] code: garura:core/components/commands/validate-work/SKILL.md:106-107
- [27] document: garura:core/components/commands/validate-work/reference/ice.md:53
- [28] code: garura:core/components/commands/validate-work/SKILL.md:32-33
- [29] code: garura:core/components/commands/validate-work/scripts/verdict.py:312-336
- [30] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:28-35
- [31] code: garura:core/components/commands/validate-work/scripts/verdict.py:110-117
- [32] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:76-82
- [33] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:128-134
- [34] code: garura:core/components/commands/validate-work/scripts/verdict.py:188-193
- [35] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:187-196
- [36] code: garura:core/components/commands/validate-work/scripts/verdict.py:105-107
- [37] code: garura:core/components/commands/validate-work/scripts/verdict.py:219-221
- [38] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:136-157
- [39] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:154-164
- [40] code: garura:core/components/commands/validate-work/scripts/run_eval.py:28-30
- [41] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:207-217
- [42] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:111-120
- [43] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:122-126
- [44] code: garura:core/components/commands/validate-work/scripts/verdict.py:181-184
- [45] code: garura:core/components/commands/validate-work/SKILL.md:109
- [46] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:248-253
- [47] code: garura:core/components/commands/validate-work/scripts/verdict.py:266-267
- [48] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:241-246
- [49] code: garura:core/components/commands/validate-work/SKILL.md:99
- [50] code: garura:core/components/commands/validate-work/scripts/verdict.py:237-263
- [51] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:255-261
- [52] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:263-267
- [53] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:269-274
- [54] code: garura:core/components/commands/validate-work/scripts/run_eval.py:302-316
- [55] code: garura:core/components/commands/validate-work/scripts/own_tests.py:75-91
- [56] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:219-224
- [57] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:33-42
- [58] code: garura:core/components/commands/validate-work/reference/audit-request.md:1-2
- [59] person: statement-2026-12-28.md:4
- [60] code: garura:core/components/commands/validate-work/SKILL.md:118-125
- [61] document: garura:core/components/commands/validate-work/reference/ice.md:55
- [62] code: garura:core/components/commands/validate-work/reference/run.yaml:1-5
- [63] test: garura:core/components/commands/validate-work/scripts/test_run_manifest.py:27-34
- [64] test: garura:core/components/commands/validate-work/scripts/test_run_manifest.py:37-50
- [65] code: garura:core/components/commands/validate-work/scripts/lens_run.py:136-149
- [66] test: garura:core/components/commands/validate-work/scripts/test_lens_run.py:116-130
- [67] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:206-215
- [68] code: garura:core/components/commands/validate-work/scripts/verdict.py:86-88
- [69] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:217-226
- [70] document: garura:core/components/commands/validate-work/reference/ice.md:24
- [71] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:41-46
- [72] test: garura:core/components/commands/validate-work/scripts/test_lens_run.py:76-84
- [73] document: garura:core/components/commands/validate-work/reference/ice.md:51
- [74] code: garura:core/components/commands/validate-work/scripts/verdict.py:280-283
- [75] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:276-279
- [76] document: garura:core/components/commands/validate-work/reference/ice.md:50
- [77] document: garura:core/components/commands/validate-work/reference/ice.md:26
- [78] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:283-302

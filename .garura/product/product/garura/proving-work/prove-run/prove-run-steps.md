# Feature: Say whether a run did every step, with proof

Serves: bi-51   ·   Stage: confirmed - 2026-12-28

## Intent
Each run begins on record and ends with one verdict, done or incomplete, which a script reads from the run's own files and the session's record: every step left its result in this run and in order, the person was shown the page and typed the answer, the depth is the one chosen, each role asked and handed its work in, and what could not be checked is said plainly [1] [2] [3].

## Context
- Who: the command, at its first step and at its last [2] [4]; the command's check, a script that reads the run's files and the session's record [5] [6]; a person who relies on the work, who types the command and reads the close (A8).
- Depends on: A8, Q22.
- Read first: bi-51; the capability's rules; Let each agent see only what it may.
- Out of scope: which product the run is on (C1); what each depth and each setting does, and the default of the evidence setting (C20); asking and recording a stop, and approvals, which are kept at every setting; what the context tool answers; what agents were given or opened (fn-keep-agents-to-limits); why a session's record cannot be read.

## Expectation
- What the person sees and enters:
  - At the start: the command they typed, and a depth when they typed one [2].
  - Until the close, nothing more. Then "Every step of the run was done, in order." or "The run is incomplete." with each thing missing; then the warnings, what was turned off and what was left out [7].
  - When what the agents opened could not be checked, the close ends with "What the agents opened was not checked: <why>." [8].
  - The run record, in the issue's evidence [9]: it names the depth and where it came from [10], and what each role was told and from where [11].
- When it is refused:
  - Leave out an optional step > not optional
  - Leave out an optional step > no reason
  - Check the run > something missing
  - Check the run > never started
  - Check the run > no summary
  - Check the run > a summary at full
- What the product keeps:
  - A run of a command, as DATA.md names it [12].
  - Each optional step left out, with why, in the run [13].
  - In the run check's result: what is missing or out of order [14]; the depth and what it comes to in plain words [10]; for the stop, its switch and value, whether it was answered or skipped, and whether the words were found in the session [15]; that the agents or the typed words were not checked, and why [16] [17].
  - The status of the command's run, done or incomplete, with its words [18].
  - A run record [19] [20]; a short one says "What the agents opened was not checked." when that is so [21].
- What it sends: nothing beyond the close.
- Rules:

  **Each run starts on record**
  - A run that never closed is gone on with at the next start, unless a new one is asked for; at evidence off only a run that waits for the person, or whose judged lessons wait for their page [22] (proven by [23]), is gone on with [24].
  - A new run takes away the page and the answers of the run before [25]; only a yes to a risky approach still counts, for as long as DATA.md says (fn-get-yes-before-risky-work, fn-fix-defect-test-first) [26].
  - A result counts only when it is not older than the start; what the command makes just before it starts counts from the end of the run before [27].

  **Every step left its result, in this run and in order**
  - A result counts when it is there, made in this run, holds the value asked for, and is not older than the brief it answers [28].
  - An agent's step counts only from a brief an agent was started from [29].
  - In a build each task has a commit of its own [30].
  - Only an optional step may be left out, with its reason; at the lighter settings one left undone is named as left out [13] [31].

  **The person saw the page and typed the answer**
  - Words an agent wrote, or a line the coding agent added, are never the person's answer [32].
  - A stop whose switch is off needs no record at the lighter evidence settings; at full a skip must be recorded [15].
  - A yes to a risky approach answers its stop in later runs while DATA.md says it counts; whether the words were typed and the page shown is then looked for in the run it was given in [26].
  - A stop skipped while its switch is on is not answered [15].

  **The run worked at the depth that was chosen**
  - The settings kept for the run must say what the depth script says now; a file written or changed by hand is named [33].
  - A level the run worked at must be one the person typed in the session [33].

  **Each role asked what it must know and handed its work in**
  - The command never calls the context tool; a role uses only its own commands, in its own role [34].
  - Work written before a person settled it, an outside answer approved with no page, or something taken by a setting while the stop is on, leaves the run incomplete [35].
  - Where a command still lists its pages, only the gatherer calls the tool [36].

  **The close: done or incomplete**
  - Done only when nothing is missing or out of order, no agent leaked and every stop is answered [3].
  - A run with a step missing stays open, to be done and checked again [18].
  - A list of steps that cannot be read is never a pass [37].
  - At evidence off nothing is checked, and the close says so [38].

  **What could not be checked is said**
  - Decided, not built yet: a run whose agents were not checked closes as incomplete, never as done, and says so (Q22) [39].
  - Today such a run closes as done when nothing else is missing [40] [41].
  - "No agent read what it may not see." is said only when it was checked [8].

  **The run record**
  - At summary the record holds the command's words whole, with the depth, what was turned off, the check and what each role was told; it has no limit of words [19] [42].
  - At full the check adds the depth, the practice pages or what each role was told, the decisions recorded and the run check, each once however often it runs [20].
  - A run has one short record however often it is checked [43].
- Acceptance criteria:

  **Each run starts on record**
  - Given a run that never closed, when the command starts again, then that run goes on [24] (proven by [44])
  - Given a run that closed, when the command starts again, then a new run begins [24] (proven by [44])
  - Given a file left by an earlier run, when the run is checked, then it does not count [27] (proven by [45])
  - Must never: an answer given in an earlier run counts in a new one [25] (proven by [46]), but for that yes [26]
  - Must never: a run starts unrecorded at any evidence setting [2] (proven by [47])

  **Every step left its result, in this run and in order**
  - Given every step done in order, when the run is checked, then it closes as done and names what was left out [28] (proven by [48])
  - Given a result older than its brief, when the run is checked, then that step is named out of order [28] (proven by [49])
  - Given any one step left out, when the run is checked, then it is named and the run is incomplete [14] (proven by [50])
  - Must never: a check that failed counts as a step done [28] (proven by [51])
  - Must never: an optional step is left out without a word at full evidence [13] (proven by [52])

  **The person saw the page and typed the answer**
  - Given an answer the person never typed, when the run is checked, then the stop is named: "the person typed no such words in this run; record the reply exactly as they typed it" [15] (proven by [53])
  - Given a page the person was not shown word for word, when the run is checked, then the stop is not answered [15] (proven by [54])
  - Given a page changed after the answer, when the run is checked, then the stop is not answered [15] (proven by [54])
  - Given a risky approach's yes and a page now in other words, when checked, then the stop is answered [26] (not proven by a test)
  - Must never: words of an agent count as the person's answer [32] (proven by [55])
  - Must never: a page of an earlier run stands for the page of this one [15] (proven by [46]), but for such a yes [26]

  **The run worked at the depth that was chosen**
  - Given a settings file written by hand, when the run is checked, then it is named: "does not say what depth.py says now" [33] (proven by [56])
  - Given a run at deep that the person never typed, when the run is checked, then it is named: "the person typed no such level" [33] (proven by [57])
  - Given the person typed "--depth deep", when the run is checked, then the depth reads "Depth: deep, from what the person typed." [10] (proven by [57])
  - Must never: a level nobody chose changes what the run checks [33] (proven by [57])
  - Must never: the run record names the depth more than once [10] (proven by [58])

  **Each role asked what it must know and handed its work in**
  - Given an agent that never asked, when the run is checked, then "the <role> never asked what it must know" is named [59] (proven by [60])
  - Given an agent that handed nothing in, when the run is checked, then "what the <role> hands in (<job>)" is named [59] (proven by [61])
  - Given an agent that asked in another role, when the run is checked, then it is a leak [34] (proven by [62])
  - Must never: work written before the person settled it goes unnamed [35] (proven by [63])
  - Must never: an outside answer counts as approved with no page the person saw [35] (proven by [64])

  **The close: done or incomplete**
  - Given a whole run, when it is checked, then the status reads done [3] (proven by [48])
  - Given a run never started, when it is checked, then it closes as incomplete [4] (proven by [65])
  - Given a missing step, when the run is checked, then the run stays open [18] (proven by [66])
  - Must never: a run whose list of steps cannot be read closes as done [37] (proven by [67])
  - Must never: a run with any step left out closes as done, at any depth [3] (proven by [68])

  **What could not be checked is said**
  - Given no session record, when the run is checked, then the leaks read "not checked" and the stop's words "not checked" [16] (proven by [69])
  - Given an agent whose own record is gone, when the run is checked, then the close says what was not checked [16] (proven by [70])
  - Decided, not built yet: Given no session record and every step done, when the run is checked, then it closes as incomplete and says the agents were not checked [39] (not proven by a test)
  - Must never: the close says no agent read what it may not see when that was not checked [8] (proven by [69])
  - Must never: Decided, not built yet: a run whose agents were not checked closes as done [39] (not proven by a test)
  - Must never: a short record leaves out that the agents were not checked [21] (not proven by a test)

  **The run record**
  - Given a run at full checked twice, when the record is read, then it holds "## Run check" once [20] (proven by [71])
  - Given a run at full, when the record is read, then it holds "## Depth" once [20] (proven by [58])
  - Given a run at summary with no words from the command, when it is checked, then nothing is checked yet [72] (not proven by a test)
  - Must never: a short record cuts the command's words [42] (proven by [73])
  - Must never: a command writes a run record by hand at light [9] (proven by [47])
- Example: the tech lead types /design-tech at 09:00; it stops for a question, and at 09:20 /design-tech goes on with the same run. They type "yes, use this design", the close finds those words in the session, and it says "Every step of the run was done, in order." The record of 46 words says what was decided, the depth, and "Check: every step was done, in order." On another run a reviewer was never started, and the close says "The run is incomplete. no agent was started from code-reviewer-2.md."

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-19-to-26.md:5
- [2] code: garura:core/components/commands/_shared/run_check.py:16-26
- [3] code: garura:core/components/commands/_shared/run_check.py:1332-1339
- [4] code: garura:core/components/commands/_shared/run_check.py:1448-1452
- [5] code: garura:core/components/commands/_shared/run_check.py:71-73
- [6] code: garura:core/components/commands/_shared/run_check.py:63-65
- [7] code: garura:core/components/commands/_shared/run_check.py:1364-1385
- [8] code: garura:core/components/commands/_shared/run_check.py:1374-1377
- [9] code: garura:core/config.yaml:81-89
- [10] code: garura:core/components/commands/_shared/run_check.py:1399-1403
- [11] code: garura:core/components/commands/_shared/handoff.py:1709-1726
- [12] code: garura:core/components/commands/_shared/run_check.py:474-476
- [13] code: garura:core/components/commands/_shared/run_check.py:746-756
- [14] code: garura:core/components/commands/_shared/run_check.py:1312-1339
- [15] code: garura:core/components/commands/_shared/run_check.py:1175-1211
- [16] code: garura:core/components/commands/_shared/run_check.py:1323-1328
- [17] code: garura:core/components/commands/_shared/run_check.py:1200-1202
- [18] code: garura:core/components/commands/_shared/run_check.py:1388-1398
- [19] code: garura:core/components/commands/_shared/run_check.py:1417-1433
- [20] code: garura:core/components/commands/_shared/run_check.py:1399-1408
- [21] code: garura:core/components/commands/_shared/run_check.py:1425-1426
- [22] person: statement-2026-12-28.md:9
- [23] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:709-726
- [24] code: garura:core/components/commands/_shared/run_check.py:469-473
- [25] code: garura:core/components/commands/_shared/run_check.py:474-494
- [26] person: statement-2026-12-25-approved-risk.md:6, 13-16
- [27] code: garura:core/components/commands/_shared/run_check.py:834-841
- [28] code: garura:core/components/commands/_shared/run_check.py:879-933
- [29] code: garura:core/components/commands/_shared/run_check.py:967-1005
- [30] code: garura:core/components/commands/_shared/run_check.py:858-877
- [31] code: garura:core/components/commands/_shared/run_check.py:1272-1281
- [32] code: garura:core/components/commands/_shared/session_reads.py:120-144
- [33] code: garura:core/components/commands/_shared/run_check.py:1215-1225
- [34] code: garura:core/components/commands/_shared/handoff.py:1682-1697
- [35] code: garura:core/components/commands/_shared/handoff.py:1729-1751
- [36] code: garura:core/components/commands/_shared/run_check.py:1229-1245
- [37] code: garura:core/components/commands/_shared/run_check.py:79-83
- [38] code: garura:core/components/commands/_shared/run_check.py:1438-1441
- [39] person: statement-2026-12-21-c20.md:1
- [40] code: garura:core/components/commands/_shared/run_check.py:1332
- [41] document: garura:README.md:56-58
- [42] person: statement-2026-12-28.md:4
- [43] code: garura:core/components/commands/_shared/run_check.py:1411-1414
- [44] test: garura:core/components/commands/_shared/test_run_check.py:222-226
- [45] test: garura:core/components/commands/_shared/test_run_check.py:170-175
- [46] test: garura:core/components/commands/_shared/test_run_check.py:281-284
- [47] test: garura:core/components/commands/_shared/test_count_calls.py:104-111
- [48] test: garura:core/components/commands/_shared/test_run_check.py:88-93
- [49] test: garura:core/components/commands/_shared/test_run_check.py:122-128
- [50] test: garura:core/components/commands/_shared/test_manifest_support.py:744-766
- [51] test: garura:core/components/commands/_shared/test_run_check.py:177-181
- [52] test: garura:core/components/commands/_shared/test_run_check.py:183-214
- [53] test: garura:core/components/commands/_shared/test_run_check.py:234-242
- [54] test: garura:core/components/commands/_shared/test_run_check.py:264-280
- [55] test: garura:core/components/commands/_shared/test_run_check.py:244-249
- [56] test: garura:core/components/commands/_shared/test_run_check.py:320-323
- [57] test: garura:core/components/commands/_shared/test_run_check.py:305-318
- [58] test: garura:core/components/commands/_shared/test_run_check.py:296-303
- [59] code: garura:core/components/commands/_shared/handoff.py:1676-1707
- [60] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:127-136
- [61] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:138-145
- [62] test: garura:core/components/commands/_shared/test_handoff.py:917-929
- [63] test: garura:core/components/commands/_shared/test_handoff.py:937-943
- [64] test: garura:core/components/commands/_shared/test_handoff.py:944-953
- [65] test: garura:core/components/commands/_shared/test_run_check.py:216-220
- [66] test: garura:core/components/commands/_shared/test_run_check.py:508-514
- [67] test: garura:core/components/commands/_shared/test_run_check.py:228-230
- [68] test: garura:core/components/commands/_shared/test_manifest_support.py:732-766
- [69] test: garura:core/components/commands/_shared/test_run_check.py:498-506
- [70] test: garura:core/components/commands/_shared/test_run_check.py:488-496
- [71] test: garura:core/components/commands/_shared/test_run_check.py:110-120
- [72] code: garura:core/components/commands/_shared/run_check.py:1442-1447
- [73] test: garura:core/components/commands/_shared/test_settings.py:375-384

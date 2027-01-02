# Feature: Show where an issue stands and which command comes next

Serves: bi-48   ·   Stage: confirmed - 2027-01-02

## Intent
A script reads the files, git and the tracker and prints where one issue stands, its tasks, runs, questions, pull request, QA verdict, approvals and what is owed, then the next command from one fixed table and why; it changes nothing, and guesses nothing it could not read [1] [2] [3] [4].

## Context
- Who: anyone on the team, at a terminal in the repository, on any branch, types /view-work [5]; the product, a script, prints the view, and the command shows its output [6].
- Depends on: A2, A45, A60, A63, A68, A73, Q13, Q50.
- Read first: bi-48; the capability's rules.
- Out of scope: the view of all open work, or of one product's; doing what the view names: ticking a task, answering a question, giving a yes, reviewing, running QA, merging, accepting a finding; the questions of the product model; what a run did; reaching the tracker again.

## Expectation
- What the person sees and enters:
  - Nothing, or an issue number (#42); all or a product's name gives the other view, and a word that is not all and not a number is a product [7].
  - The script's output, then one line in plain words: the next command and why [6].
  - "Tasks: 1 done, 1 open.", then each task and checkpoint, marked done or open; "Tasks: no plan yet." with none [8].
  - "Pull request: #9, open, no review yet.", or approved, changes requested, for an older commit, fixed since, or every one left accepted; "Pull request: none open." with none [9].
  - "QA verdict: pass." or "QA verdict: none yet."; under a pass for what was checked, "for what was checked; not checked: <what>" [10].
  - Under "Last run of each command:", each command that ran, with its time; "none yet." when none ran [11].
  - Under "Approved:", one line each: 'the owner approved at /shape-work on 2026-12-13: "yes, go"' [12] (proven by [13]).
  - Under "Owed (accepted in the review, not fixed):", one line for each finding: its id, its place, what is wrong, who accepted it, the date, why, and until when or that the acceptance ended; under "Not checked, and owed:", "The quality guard was off" [14] [15].
  - Under "Open questions:", one line for each question, else "none." [16].
  - "Next: /build-work #42, because tasks in the task list are still open.", or "Next: nothing, because ..." [17].
  - With nothing to show, one sentence and nothing more [18]. With the tracker down, "(title not read)" in place of the title, and the note "The tracker could not be reached: <why>" [19] [20].
- When it is refused:
  - See one issue's work > no current issue
  - See one issue's work > not a repository
  - Join the task list with the plan > they disagree
  - Read a command's status > it cannot be read
  - Read the tracker > cannot be reached
  - Read the tracker > a writer who may not write to the repository
- What the product keeps: nothing [3]. It reads the open questions of the work, the QA verdict, the acceptances of findings, and the approvals of the issue, here or on its branch, as DATA.md names them [21] [22] [23] [24].
- What it sends: nothing; the tracker is only read [25].
- Rules:

  **Which issue it shows**
  - The branch's issue is the number in its name, as in feature/42-bookings [26] (proven by [27]).
  - A branch whose name holds no number gives the issue its plan names [28].
  - A typed issue whose plan is not here is read from its own branch, the local one before the remote one [29] [30] (proven by [31]).
  - A plan here that names another issue is never read as this issue's [32].

  **Tasks and checkpoints**
  - Only the task list says what is done; a box inside a plan's block is what to check, never a tick [33] [34] (proven by [35]).
  - The two files are joined by task number, and checkpoints by their place [36] (proven by [37]).
  - Each disagreement prints as a note: a task in one file only, another title, another order, a task twice, a line in another style [38] [39] (proven by [40] [41] [42]).
  - With no plan, only the task list is read [39] (proven by [43]).

  **The last run of each command**
  - A run record's name gives its command and its time; the newest of each command wins [44] (proven by [45]).
  - Records are read here and on the issue's branch [46].
  - A step left mid-way prints beside the run: "(status: step 3)" [11] (proven by [27]).
  - A run with evidence off says it kept no record, and when it started [47] [48] (proven by [49]).
  - A status with no run record prints "no run record (status: step <n>)" [50].

  **Open questions**
  - A question of the issue is open when it has no answer, or when its decision is "deferred" [21] (proven by [51]).
  - Each bullet under the plan's Open questions is open, apart from a bullet that says none or nothing [21] (proven by [51]).

  **The pull request**
  - The pull request is the branch's; else the newest the tracker finds for the issue, an open one first, else a merged one [52] (proven by [53]).
  - With code repositories set, each the issue needs shows its branch, pull request and landing (A45, A60).
  - The review comes from the newest verdict comment; one for an older commit than the head is stale [54] (proven by [55]).
  - A finding a later commit names counts as fixed [56] (proven by [57]).
  - Once merged, the view gives the rollback plan's place, "and on the pull request" [58] [59] (proven by [60]).

  **The QA verdict**
  - The verdict is read from the pull request's comments, then, once merged, from the issue's, then from the last QA run's record [22] [61] (proven by [62]).
  - Code repositories have their own verdicts [63]; the view shows one, the session's or the first not landed (A68). Q50 asks for all.
  - A verdict counts only when its writer may write to the repository [64] (proven by [65]).
  - The part not checked comes from the newest verdict's "Not checked" line [66] (proven by [62]).

  **What a person approved**
  - The list shows only when there is at least one yes [12].

  **What is still owed**
  - Acceptances are read from the issue's record and the pull request's comments; the newest of each finding counts [24] [68] (proven by [69]).
  - The quality guard was off when the newest review says so, or, with no review that says, when the project's setting turns it off [70] (proven by [13]).

  **The next command**
  - Rows, top first: no plan, /shape-work; open tasks, /build-work; no pull request, closed unmerged, no verdict for the latest commit, or findings fixed since, /merge-work; changes requested, /fix-work --finding with the ids left, or accept them, or /build-work for a task never built; all must-fix accepted, or approved, /merge-work; merged, no QA verdict, /validate-work; QA ran no check, /learn-work; QA not a pass, /fix-work, suspected defect D17; validated, /learn-work; learned, nothing [71] [72] [73] (proven by [74] [57]).
  - With several code repositories, the rows read one's tasks, request and verdicts: the session's, else the first not landed (A73, A68).
  - A committed fix with no plan skips the first row, so it is reviewed first (A63).
  - Learned means here what it means for Drift: /learn-work has finished on the issue [90] and left its mark in the issue's folder [89]. After a run over several issues, each of them counts as learned from [91]. A yes given at /learn-work is not enough, because the run can still stop after it.
  - The mark is read here or on the issue's branch, as the run records are [46]. So it counts before it has landed, and until then Drift still lists the issue [92].
  - Decided on 2027-01-01, and not built yet: the two rules above. Today a run record of /learn-work, or a yes given there, counts as learned [67] (proven by [62]), so only one issue of a run over several does [93].
  - The reply adds the command and why as the table gave it [75] [76].

  **Nothing to show**
  - The run ends well, as a printed view, when the view is empty [77] (proven by [78]).
  - The sentence names how to go on: /view-work #<n> or /view-work all [79].

  **The same view every time**
  - No model builds the view [2] [80] (proven by [81]).
  - The command never fills in a title, a review or a verdict the script could not read [4].
  - A machine-readable form of the view gives the row of the table too [75] [82].

  **Nothing changes**
  - No file is opened for writing; git is only read, by show, ls-tree, rev-list, for-each-ref and branch --show-current [25] (proven by [83]).
  - The tracker is read by view-issue, list-issues, view-pr and find-prs alone [25] (proven by [83]).
  - The command never runs the command the view names; the person types it [84].
  - The command never reads the hidden eval [85].

  **When the tracker is down**
  - The tasks, the runs, the questions and what is owed still print from the files [20] (proven by [86]).
- Acceptance criteria:

  **Which issue it shows**
  - Given the branch feature/42-bookings, when the person types /view-work, then the view is of #42 [26] (proven by [27])
  - Given the branch main and the plan of #42 only on its own branch, when the person types /view-work #42, then its tasks are read from that branch [29] (proven by [31])
  - Given a branch with no number whose plan names #7, when the person types /view-work, then the view is of #7 [28] (not proven by a test)
  - Must never: a plan that names another issue is shown as this issue's plan [32] (not proven by a test)
  - Must never: a view is shown of an issue the person did not type and the branch does not hold [79] (proven by [78])

  **Tasks and checkpoints**
  - Given a task list with task 1 ticked and task 2 open, when viewed, then "Tasks: 1 done, 1 open." [8] (proven by [27])
  - Given task 3 in the task list and not in the plan, when viewed, then a note names task 3 [39] (proven by [42])
  - Must never: a box ticked inside a plan's block counts as done [33] (proven by [35])
  - Must never: a line in another style is dropped without a word [38] (proven by [40])

  **The last run of each command**
  - Given records of build-work at 0900 on 1 and 2 December, when viewed, then build-work shows the one of 2 December [44] (proven by [45])
  - Given a status of build-work at step 3, when viewed, then its line ends "(status: step 3)" [11] (proven by [27])
  - Given a shape-work run with evidence off, when viewed, then its line says it kept no record [48] (proven by [49])
  - Must never: a command that never ran is listed [44] (proven by [45])
  - Must never: a run with evidence off reads as never started [48] (proven by [49])

  **Open questions**
  - Given a question with no answer and one answered, when viewed, then only the first is listed [21] (proven by [51] [27])
  - Given a question answered and then deferred, when viewed, then it is listed [21] (not proven by a test)
  - Given a plan whose Open questions says "None", when viewed, then "none." is shown [16] [21] (not proven by a test)
  - Must never: an answered question is listed as open [21] (proven by [27])
  - Must never: a bullet that says none is listed as a question [21] (not proven by a test)

  **The pull request**
  - Given an approving verdict for the head commit, when viewed, then it reads approved [54] (proven by [55])
  - Given that verdict and a newer head, when viewed, then it reads as for an older commit [54] (proven by [55])
  - Given a merged one whose branch was deleted, when viewed, then it is found [52] (proven by [53])
  - Given an issue in web-app and api, when viewed, then the three show for each (A60)
  - Must never: a verdict for an older commit reads as approved [54] (proven by [55])
  - Must never: the rollback plan's place is shown before one was written [58] (proven by [60])

  **The QA verdict**
  - Given a merged change with "QA verdict for #42: pass" on the issue, when viewed, then "QA verdict: pass." [61] (proven by [62])
  - Given a pass for what was checked that did not check the promised behaviour, when viewed, then it is named as not checked [66] (proven by [62])
  - Given no verdict anywhere, when viewed, then "QA verdict: none yet." [10] (not proven by a test)
  - Given a session in web-app, then web-app's verdict shows (A68)
  - Must never: a verdict written by someone who may not write to the repository is shown [64] (proven by [65])
  - Must never: a pass for what was checked shows without what was not checked [66] [10] (proven by [62])

  **What a person approved**
  - Given a yes at /shape-work kept for #42, when viewed, then it is listed with who, the date and the words [12] (proven by [13])
  - Given no yes kept, when viewed, then no "Approved:" part is shown [12] (not proven by a test)
  - Must never: a yes is listed that is not kept for the issue [23] (not proven by a test)
  - Must never: a person's words are changed in the list [12] (proven by [13])

  **What is still owed**
  - Given finding F1 accepted by the owner on 13 December because it ships, when viewed, then it is listed with all of these [15] (proven by [69])
  - Given the project's quality guard turned off and no review, when viewed, then it is listed as not checked, and owed [70] (proven by [13])
  - Must never: an accepted finding leaves the view while the issue is open [24] (proven by [69])
  - Must never: an acceptance whose end date passed reads as still in force [15] (not proven by a test)

  **The next command**
  - Given an open task and an approval, when viewed, then /build-work [71] (proven by [87])
  - Given two must-fix findings and a commit naming F1, then /fix-work --finding F2 [71] (proven by [57])
  - Given a merged change with no QA verdict, then /validate-work [71] (proven by [74])
  - Given a committed fix with no plan or verdict, then /merge-work, which reviews it (A63)
  - Must never: a command other than the first row that holds is named [73] (proven by [74])
  - Must never: the reply rewords the table's reason [75] (not proven by a test)

  **Nothing to show**
  - Given a branch with no number and no plan, when the person types /view-work, then the sentence says there is no current issue and names /view-work all [79] (proven by [78])
  - Must never: an empty view prints a blank screen [88] [77] (proven by [78])
  - Must never: an empty view ends as an error [77] (proven by [78])

  **The same view every time**
  - Given the same files and tracker answers, when the view is printed twice, then the two texts are the same [2] [80] (proven by [81])
  - Given the person asks why, when the command answers, then it quotes the row the script named [75] (not proven by a test)
  - Must never: the command shows its own summary in place of the script's output [6] (not proven by a test)
  - Must never: a fact the script printed as not read is filled in [4] (not proven by a test)

  **Nothing changes**
  - Given an issue with a plan, a run record and a status, when the view of one issue, the view of all open work and the machine-readable view are printed, then the files are as they were [25] (proven by [83])
  - Given those three runs, when the tracker's calls are listed, then each is a read [25] (proven by [83])
  - Must never: a file, a commit or a branch changes during the run [3] [25] (proven by [83])
  - Must never: anything is written to the tracker [3] [25] (proven by [83])

  **When the tracker is down**
  - Given the tracker down, when the person views #42, then its tasks print and the title reads "(title not read)" [20] (proven by [86])
  - Must never: a title, a review or a verdict is shown that was not read [4] (proven by [86])
  - Must never: the run stops because the tracker is down [20] (proven by [86])

  **The next command, once the work was learned from**
  - Given one /learn-work run over several issues that has finished, when one of them is viewed whose work is merged and has a QA pass, then it counts as learned from, and the next command is nothing [91] [71] (not proven by a test)
  - Given merged work with a QA pass, a yes at /learn-work and no mark in the issue's folder, when viewed, then the next command is /learn-work [90] [71] (not proven by a test)
  - Must never: an issue counts as learned from while its folder holds no mark of /learn-work [89] [90] (not proven by a test)
- Example: Priya is on main and types /view-work #42. The view reads the plan of #42 from feature/42-bookings: "Tasks: 2 done, 0 open.", shape-work last ran on 9 December and build-work on 10 December, one open question, "How many clinics at launch?", and pull request #9, changes requested, with F1, the one finding left, accepted by the owner and still owed; next is /merge-work. Nothing is reviewed or merged until she types it.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:10
- [2] document: garura:core/components/commands/view-work/reference/ice.md:10-11
- [3] document: garura:core/components/commands/view-work/reference/ice.md:9
- [4] code: garura:core/components/commands/view-work/SKILL.md:54-56
- [5] document: garura:core/components/commands/view-work/reference/ice.md:29
- [6] code: garura:core/components/commands/view-work/SKILL.md:63-67
- [7] code: garura:core/components/commands/view-work/SKILL.md:16-22
- [8] code: garura:core/components/commands/view-work/scripts/view.py:556-560
- [9] code: garura:core/components/commands/view-work/scripts/view.py:534-542
- [10] code: garura:core/components/commands/view-work/scripts/view.py:566-567
- [11] code: garura:core/components/commands/view-work/scripts/view.py:568-574
- [12] code: garura:core/components/commands/view-work/scripts/view.py:582-583
- [13] test: garura:core/components/commands/view-work/scripts/test_view.py:309-319
- [14] code: garura:core/components/commands/view-work/scripts/view.py:584-587
- [15] code: garura:core/components/commands/_shared/review_record.py:174-180
- [16] code: garura:core/components/commands/view-work/scripts/view.py:588
- [17] code: garura:core/components/commands/view-work/scripts/view.py:552-555
- [18] code: garura:core/components/commands/view-work/SKILL.md:58-61
- [19] code: garura:core/components/commands/view-work/scripts/view.py:550
- [20] code: garura:core/components/commands/view-work/scripts/view.py:396-397
- [21] code: garura:core/components/commands/view-work/scripts/view.py:125-142
- [22] code: garura:core/components/commands/view-work/scripts/view.py:391-401
- [23] code: garura:core/components/commands/view-work/scripts/view.py:403
- [24] code: garura:core/components/commands/view-work/scripts/view.py:361-386
- [25] code: garura:core/components/commands/view-work/scripts/view.py:28-30
- [26] code: garura:core/components/commands/view-work/scripts/view.py:483-484
- [27] test: garura:core/components/commands/view-work/scripts/test_view.py:289-307
- [28] code: garura:core/components/commands/view-work/scripts/view.py:486-487
- [29] code: garura:core/components/commands/view-work/scripts/view.py:493-497
- [30] code: garura:core/components/commands/view-work/scripts/view.py:259-276
- [31] test: garura:core/components/commands/view-work/scripts/test_view.py:344-349
- [32] code: garura:core/components/commands/view-work/scripts/view.py:345-348
- [33] code: garura:core/components/commands/_shared/tasks.py:26-38
- [34] code: garura:core/components/commands/view-work/scripts/view.py:116-122
- [35] test: garura:core/components/commands/view-work/scripts/test_view.py:215-218
- [36] code: garura:core/components/commands/_shared/tasks.py:40-42
- [37] test: garura:core/components/commands/_shared/test_tasks.py:131-136
- [38] code: garura:core/components/commands/_shared/tasks.py:131-139
- [39] code: garura:core/components/commands/_shared/tasks.py:212-242
- [40] test: garura:core/components/commands/_shared/test_tasks.py:94-102
- [41] test: garura:core/components/commands/_shared/test_tasks.py:138-152
- [42] test: garura:core/components/commands/view-work/scripts/test_view.py:220-222
- [43] test: garura:core/components/commands/_shared/test_tasks.py:154-158
- [44] code: garura:core/components/commands/view-work/scripts/view.py:145-152
- [45] test: garura:core/components/commands/view-work/scripts/test_view.py:229-233
- [46] code: garura:core/components/commands/view-work/scripts/view.py:353-356
- [47] code: garura:core/components/commands/view-work/scripts/view.py:278-291
- [48] code: garura:core/components/commands/view-work/scripts/view.py:575-577
- [49] test: garura:core/components/commands/view-work/scripts/test_view.py:309-317
- [50] code: garura:core/components/commands/view-work/scripts/view.py:578-579
- [51] test: garura:core/components/commands/view-work/scripts/test_view.py:224-227
- [52] code: garura:core/components/commands/view-work/scripts/view.py:297-305
- [53] test: garura:core/components/commands/view-work/scripts/test_view.py:375-384
- [54] code: garura:core/components/commands/view-work/scripts/view.py:171-192
- [55] test: garura:core/components/commands/view-work/scripts/test_view.py:198-205
- [56] code: garura:core/components/commands/view-work/scripts/view.py:162-184
- [57] test: garura:core/components/commands/view-work/scripts/test_view.py:267-285
- [58] code: garura:core/components/commands/view-work/scripts/view.py:413-419
- [59] code: garura:core/components/commands/view-work/scripts/view.py:564-565
- [60] test: garura:core/components/commands/view-work/scripts/test_view.py:321-327
- [61] code: garura:core/components/commands/view-work/scripts/view.py:23-24
- [62] test: garura:core/components/commands/view-work/scripts/test_view.py:386-404
- [63] person: statement-2026-12-25.md:13
- [64] code: garura:core/components/commands/_shared/review_record.py:69-71
- [65] test: garura:core/components/commands/view-work/scripts/test_view.py:65-67
- [66] code: garura:core/components/commands/view-work/scripts/view.py:195-202
- [67] code: garura:core/components/commands/view-work/scripts/view.py:404-411
- [68] code: garura:core/components/commands/_shared/review_record.py:129-137
- [69] test: garura:core/components/commands/view-work/scripts/test_view.py:241-261
- [70] code: garura:core/components/commands/_shared/review_record.py:118-126
- [71] code: garura:core/components/commands/view-work/scripts/view.py:72-111
- [72] document: garura:core/components/commands/view-work/reference/ice.md:12-16
- [73] code: garura:core/components/commands/view-work/SKILL.md:47-50
- [74] test: garura:core/components/commands/view-work/scripts/test_view.py:172-196
- [75] code: garura:core/components/commands/view-work/SKILL.md:50-52
- [76] code: garura:core/components/commands/view-work/SKILL.md:65-66
- [77] code: garura:core/components/commands/view-work/scripts/view.py:34
- [78] test: garura:core/components/commands/view-work/scripts/test_view.py:351-356
- [79] code: garura:core/components/commands/view-work/scripts/view.py:489-492
- [80] code: garura:core/components/commands/view-work/scripts/view.py:30-31
- [81] test: garura:core/components/commands/view-work/scripts/test_view.py:367-371
- [82] code: garura:core/components/commands/view-work/scripts/view.py:629-630
- [83] test: garura:core/components/commands/view-work/scripts/test_view.py:460-474
- [84] code: garura:core/components/commands/view-work/SKILL.md:73
- [85] code: garura:core/components/commands/view-work/SKILL.md:74
- [86] test: garura:core/components/commands/view-work/scripts/test_view.py:358-365
- [87] test: garura:core/components/commands/view-work/scripts/test_view.py:194-196
- [88] document: garura:core/components/commands/view-work/reference/ice.md:17-18
- [89] person: statement-2027-01-01-2.md:22
- [90] person: issue-1256.md:34
- [91] person: issue-1303.md:23
- [92] person: statement-2027-01-01-2.md:11-12
- [93] person: issue-1303.md:20

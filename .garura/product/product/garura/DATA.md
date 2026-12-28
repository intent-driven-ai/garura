# What Garura keeps for the product model

## A part of the model
- Facts: its id, its title, the intents it serves, its page, and for an intent or a feature its stage [1].
- States: proposed -> confirmed, by the owner's explicit yes, written by a script with the date; proposed -> dropped, by the owner's correction, with the date and the reason; proposed or confirmed -> superseded, by a stated decision, with what replaced it and the old rule's words [1] [2].
- Who may change it: the author writes it; only a script confirms or drops it [1] [3].

## A source
- Facts: what the person gave, byte for byte, never edited [4].

## A question
- Facts: the question, its proposed answer and what that rests on, or none and why [5].
- States: open -> settled, by the owner's yes as proposed or as they answered it, kept as one line: its topic, what the product does and the date; the whole question is not kept [6].

## An assumption
- Facts: one line, with what it rests on [5].

## The map of a product that exists
- Facts: each repository with the commit read, each capability with its ways in, the code behind it, its tests and its documents, and what was left out and why [7].
- States: waiting -> approved, or drawn again, by the owner's answer [8].

## An answer at a page
- Facts: the owner's words as typed, who, when, and which page [9].

## A flow
- Facts: the features it covers, who, where they start, the product pages it rests on, its screens, and its accessibility floor: the keyboard path, the focus order, the labels, the contrast and the motion [10] [11].
- States: proposed -> approved, by the person's explicit yes, with the date [12].

## A screen
- Facts: its name, its job, the features it serves, what stands on it, and its empty, loading, error and success states, with partial or permission when they can happen; a refusal by its row of the Actions table [10].

## The design system
- Facts: what in the repository it follows, the layout grid, the navigation of each person, the type scale, the colour roles, the spacing, the components used, and the states every screen shares [13].
- States: proposed -> approved, by the person's explicit yes, with the date [12].

## The page of screens
- Facts: a row for each screen of the features with no flow: the screen, who, what it shows, what the person can do and the features; with wires, its drawing in text [14].
- States: proposed -> approved, by the person's explicit yes, with the date [12].

## A question of the screens
- Facts: the question, its proposed answer, what it rests on, why it matters, and an example [15].
- States: open -> settled, by the person's yes, as proposed, kept as one line: its topic, what the product does and the date; the whole question is not kept [19].

## The no-screen page
- Facts: what the product is, the lines of the model that say no person uses it through a screen, and what would change that [16].

## A drawn page
- Facts: drawn by a script from the source of its flow, never by hand; it runs nothing and loads nothing [17].

## The approval of the screens
- Facts: the person's words as typed, who and when [18].

## The technical design
- Facts: the stack, each part with its version and an official source or UNVERIFIED; the structure; one storage entry for each thing the model keeps; one table of interfaces for each capability, each action with its retry; the one error list, each refusal under one code; the test and build commands, where code repositories are set, a test and a build command for each that needs its own (A51); what someone running it watches; the decisions; the risks [20]; where each part came from: the issue's own context, the project's, Phoenix context, or beyond it (the web, the model) [44].
- States: draft -> approved, by the person's explicit yes, with the date, when it rests on Phoenix context or beyond it (the web, the model); a design that comes only from the issue's or the project's context needs no approval [21] [44].

## The quality bar
- Facts: the floor; each enforced row with its rule, why this number, the command that gives the verdict and where it runs; each measured value with today's value and its direction; each exception with its rule, place, reason, owner and expiry date; the tools still to set up [22].
- States: written -> reviewed, by the person's explicit yes, with the date; a bar that is there is never rewritten unless someone asked [21] [23].

## A decision record
- Facts: its number, its title as a statement, its status, date, level, who decided it and where, what it affects, its effect on the business intents, why it is needed, what is chosen, what gets harder, each alternative and why it lost, the older records it replaces or amends, and the points for the person who accepts it [24] [25].
- States: proposed -> accepted, by a person's yes, naming them and the date; accepted -> amended or replaced in part, by a newer accepted record, with one forward pointer; replaced in full -> retired: the file is deleted and the register keeps one line [26] [27].
- Who may change it: the tech lead writes it as proposed; only a script, on a person's yes, accepts it [26] [28].

## The register of records
- Facts: one line for each record that stands, with its number, title and status, and one line for each retired record, with what replaced it [29].

## The issue of the work
- Facts: its number, its title, and a short body: one paragraph of what the work delivers, where its plan is kept, and, once the plan is approved, one line that links to it; the product the work is on [30] [31] [32]; where code repositories are set, the repositories it needs (A48) (recommended, R87).
- States: found or created -> linked to its plan, on the person's yes [31] [32].

## The plan
- Facts: the product model it rests on, the issue, the features it plans, an overview, the decisions, a dependency graph, the risks, the open questions, and a block for each task and checkpoint in build order [33] [34].

## A task
- Facts: its number and title, what it delivers, the criterion and "Must never" ids it covers or "setup", the files it likely touches, its check, the tasks it depends on, its size (XS, S, M or L) and its risk with why [33] [35]; where code repositories are set, the one it works in [314] (recommended, R87).
- States: open -> ticked in the task list, by the later command that finishes it [33].

## A checkpoint
- Facts: its name and what to check there: the tests pass, the build is clean [33]; where several code repositories are set, the one it is in [317] (recommended, R92).

## The task list
- Facts: one line for each task and checkpoint of the plan, in the same order; any other line is a note [33].

## The hidden eval of a feature
- Facts: a scenario for each acceptance criterion and "Must never" line, each tagged with the line it covers; the names only the build will make; each line that cannot be tested yet, with its reason; the text of each page line as it stood when written [36].
- States: written -> added to by a later run; a scenario that is there is never changed [36] [37]; recommended, R12: updated when the design changes [58].
- Who may see it: its writer and its check, and the script that runs it in /validate-work; never the planner, a reviewer, a builder or an auditor [38] [128].

## A work item of the tracker (recommended, R8, R9)
- Facts: an epic for one vertical slice, with a title that says what a person can see the product do, or a story for one feature, under its epic, written from its feature's and its capability's intent, context and expectation [40] [41].
- States: proposed -> made, on the person's yes; made -> changed, on one approval [42] [43].

## A step library of a kind of surface (recommended, R10)
- Facts: the kind of surface; its sentences, each one exact action or one exact check, with what a runner does for it [45] [46].
- States: proposed as a context update -> approved by a person, then used by an eval; or rejected [47].

## The approval of the plan
- Facts: the person's words as typed, who and when [39].

## The start of a task
- Facts: the commit the task starts from, each file already changed then with its fingerprint, the task, and whether it ended [48] [49].
- States: begun -> ended, when its commit is made; begun again after a stop and before a new commit, it keeps its first start [49].

## The red result of a task
- Facts: each line the task covers, its tests and their result, the fingerprint of each test file, and any warning [50].

## The green result of a task
- Facts: the tests run, failed and skipped, each line still failing in the page's words, the build's result, the round, the tries, and whether the tests are unchanged since red [50].

## The checks of the quality bar
- Facts: each row with its command, and pass, fail or not run with why; the rows left out at light [51].

## The guard's answer
- Facts: each finding with its move, kind, file, line and text; how many of Garura's own files it did not read [52].

## The approach to risky work
- Facts: the approach in three to five sentences and its contract; the findings of each look; the person's yes as typed, or why the risky words of the task or the fix do not mean risk here [53] [54]. With the yes: when and on which computer it was given [323] [324], and word for word what was approved: the approach, its contract, the task or the defect's scope, the feature pages it covers, and what cannot be undone [323].
- One risk: the same issue, the same command, and the same task of /build-work or reported defect of /fix-work. The same risk in two tasks, or in /build-work and then in /fix-work, is asked for each; the yes to a plan is no yes to an approach [325].
- States: approved -> still approved in every later run of that command on the issue, whether the run before broke off or closed, while all of what was approved is word for word the same; approved -> asked again, on any difference or any doubt, or on another computer. A later run goes on with the approach kept here and does not write it again (A75). A script compares them, never the page: a page in other words is no reason to ask [323].
- With the doubt check off, who is asked stays as today (Q52): /build-work shows its page, which says that nobody doubted the approach; /fix-work asks only when its own stop is on [327]. A yes given then is recorded with no findings to wait for; the work may end with no yes, but never on one whose approach changed after it; a run that is not broken off stays as it was at standard and deep [326].
- Who may use it: the runs on the computer where the yes was given; on another the person is asked once more [324].

## The commit of a task
- Facts: the task's own files and its tick; a conventional message naming each criterion it meets, and the line "Issue: #<n>" [55] [56]. The line names the issue only as fn-name-issue-where-id-means says [313].

## The approval of a build's start
- Facts: the person's words as typed, who and when, when the stop of /build-work is on [57].

## The work of an issue once its build started (recommended, R12)
- Facts: the features it builds, fixed from the start of its build [58].
- States: building -> abandoned, when a feature it builds changes [58].

## A usage guide (recommended, R11)
- Facts: the kind of surface, how to reach it, and the steps a person takes there for each built feature [59].
- States: written with the build -> gains the part of each feature built later [60].
- Who may see it: written by the builder; read by the hidden eval [60].

## The test service setting (recommended, R13)
- Facts: the model or service that writes and runs the project's tests, apart from the model that builds the code [61].
- Who may see it: read by the build of a task, and, recommended, R18, by a fix [61] [75].

## A defect report
- Facts: the issue's title and text, or the person's words, word for word; for a finding of a review, its id, severity and what is wrong in the reviewer's words, with the pull request [62] [63].

## A filed defect issue
- Facts: a short title, a body saying what the person did, saw and expected, in their words, and the type Bug or the label bug [64]; recommended, R71: the story whose work brought it in, as its parent, and its severity [277].

## A defect analysis
- Facts: the outcome (fix, test, new need, cannot reproduce, needs a decision, needs a design), a one-sentence summary, the steps and what was seen and expected, the place, the cause (what and why), the feature and criterion it breaks, the scope (each file and what changes in it), for a missing test the one line that gives the behaviour and how it reads broken, the sources, what was tried, and the question for the person [65]; where code repositories are set, the one that holds the cause [314] (recommended, R87).
- Who may see it: the analyst; the test writer sees only its part (the steps, the wrong and the right result), the builder only its part (the cause and the scope) [65] [66].

## The tests a defect already has (recommended, R16)
- Facts: each test the project already has for the broken behaviour, whether it passes, and why it passes while the defect is there [73].
- Who may see it: the test writer's part of the analysis only [73].

## A defect understood again (recommended, R17)
- Facts: what the tries showed, the updated cause and scope, the earlier understanding with why it changed, and each test added, changed or removed with its reason, and how many times it was understood again [74] [101].
- States: analysed -> tries ran out -> analysed again -> tests updated and seen to fail -> fixed again [74]; at most twice, then tries ran out -> stopped, and what was tried is shown to the person [101].

## The red and green results of a fix
- Facts: what was expected, the result (passed, failed, did not run, timed out) and the wrong result in plain words; never a line of the test's output, which is kept in a log for the run record [67].

## The frozen tests of a fix
- Facts: each test file with its fingerprint, taken when it was seen to fail [68].

## The proof of a guarding test
- Facts: the results on the code, on an unchanged copy and on the copy with the line broken, and the break [69].

## A restored quality bar
- Facts: the files the finding may change, what was put back, the places left for a hand, whether the guard is clean, and what it still finds [70].

## The commit of a fix
- Facts: a "fix" subject, ending with the finding and the issue for a finding; a body that opens with the cause and says how it was proved; the line "Issue: #<n>"; the tests and the scope's files [71] [72]. The line names the issue only as fn-name-issue-where-id-means says [313].

## The pull request of the work
- Facts: its number, address and base, whether the host's base is the one asked for, and whether it was opened or updated; its title and body: what it delivers, the tasks, the criteria covered, the self-review and "Closes #<n>" [76] [77], which stands there only when no other repository of the issue waits [322] (A42). It names the issue only as fn-name-issue-where-id-means says [313]. For a fix with no plan, its title is what the commit says now works, and its text says what the commits say and, when one is named, the promise that was broken (A61).
- States: opened -> updated by a later review; merged only by /merge-work, on a person's yes unless the project turned that stop off [76] [78] [113] (Q9).

## The self-review
- Facts: a checklist of the change: its scope, size, stray lines, tests, commit subjects, secrets, docs and unfinished notes, each ticked, crossed with its place, or left to a person [79].
- Who may see it: the readers of the pull request; never a reviewer [79].

## What a reviewer receives
- Facts: the diff with no commit message, the files it touches, the feature pages and their capability pages, the design and the quality bar, the criteria, the scan's matches, and in a second review the last findings and the lines changed since [80]. For a fix with no plan, the one criterion it broke, when one is named, and beside it the defect as it was reported (A61).

## A reviewer's report
- Facts: its findings, each with a label, a place, what is wrong and the fix; the coverage reviewer's criteria, covered or not; its answer on each scan match and each earlier finding [81] [82].
- Who may see it: its reviewer and the script that decides the verdict; never another reviewer [80].

## A finding of a review
- Facts: its id, which means the same finding in every later review of the pull request; its label (Critical, Required, Optional or Nit); its place and other places; what is wrong; the fix; who found it; the criterion it names; for a weakened bar, its move [83] [84].
- States: standing -> fixed, by a later review; standing -> accepted by a person, and owed [84] [85].

## The verdict
- Facts: approve or changes requested, its reasons, the count of each label, the must-fix ids, the criteria with no test, the commit and the depth [86].
- Who may change it: only the script that decides it, never a person or a command by hand [87].

## The verdict comment
- Facts: the verdict and the findings in plain words, worst first, what nobody looked at, and a hidden block of the findings for the next command; one for each commit at each depth [88] [89].

## The approval of a verdict
- Facts: the person's words as typed, who and when, when the stop of /review-work is on [90].

## An acceptance of findings
- Facts: the pull request, who, when, why, until when, and each finding accepted; the same text on the pull request and in the issue's record, committed on its branch [91]; where code repositories are set, the one it counts for [318].
- States: standing -> ended, on its end day [92].

## A check of the whole built work (recommended, R19, R21)
- Facts: a result for each standard, with how and where it was checked; each standard not checked, with its reason; each decision record or document missing or incomplete; each standard that passed before and fails now [93] [94] [95] [96].
- States: kept beside the earlier checks, never written over [96].

## The way back of a finding (recommended, R20, R22)
- Facts: who it went to (the developer, the test writer or a person), what is wrong, where, and what must be true again; the rounds it has come back, and each round's verdict [97] [98].

## The review rubric (recommended, R23)
- Facts: what counts as a pass, whether the verdict of the rule may stand without asking a person, and how many rounds come before a person decides [99] [100] [98].
- Who may change it: the team, for the project [100].

## A file left uncommitted
- Facts: its path; its state, new, changed or deleted; where it was placed: the work's own, with its group and task; nobody's, with a proposed answer and what it rests on; or a secret, with why [102].
- States: left -> committed with the work, set aside, or ignored, by a script for the work's own and by the person's answer for a file nobody placed; a secret stops the run [102] [103].

## A file set aside
- Facts: its path, its state, the commit it was at, and where its copy is [104].
- States: set aside -> back, at the end of the run; or kept as it is now, with its copy, when it changed meanwhile [104].

## The ready check
- Facts: the pull request, its head and base, the verdict and whether it is fresh, the person's review on the host, each blocker, the must-fix findings, what is owed, whether it is behind, whether it needs an acceptance, and notes [105].
- Who may change it: only the script; a later check is kept beside it, never over the one the person said yes to [106].

## The approval of a merge
- Facts: the person's words as typed, who and when, and the page they said yes to [107].
- Who may see it: anyone who reads the issue's approvals on the base, where it is committed [107].

## The merge
- Facts: the pull request, its style, its merge commit, whether it recovered from an error of the host, whether the base was pulled, which branch was deleted or kept and where, and who closed the issue [108].

## The rollback plan
- Facts: the pull request, the issue, the merge commit and the day it landed; two to four signs; the steps; what a revert does not undo, with what else to do; how long it takes, or "not measured" [109].
- States: before the merge, its merge commit to be filled in -> after the merge, with the real merge commit, in the issue's committed records and one comment on the pull request [110] [111].

## The record of a merge run
- Facts: what landed, the merge commit, what is still owed; at "full" also what was committed and left out, the verdict and its commit, the checks, the yes or the skipped stop, what was accepted and why, the style, whether it recovered, and what was deleted and closed [112].

## The evidence of a plan's landing (recommended, R24)
- Facts: each commit on the plan's branch with the pull request and review that covered it, or listed as skipped; each Done item with its closed issue and its commits; each open item; the test and lint run it cites [114].

## A group of issues in one change (recommended, R25)
- Facts: the ready issues grouped, each in its own place in its plan, slice and epic; the one branch, with each issue's commits apart; the one pull request that names them all [115].
- States: grouped -> each issue closed, by the one merge [116].

## The list of protected names (recommended, R26)
- Facts: the client and company names a project protects [117].
- Who may see it: the scan of each push; it is kept on the machine, outside every repository [118].

## The lens plan
- Facts: each lens, whether it runs and why not, its mode, the numbers and tools of the quality bar it uses, the rows it could not use and why, what it is given and what it must never be given; each lens not planned and why [119].
- Who may change it: only the script that plans it [119].

## The names map
- Facts: each name the hidden eval uses, with the value the build gives it, or the command that sets it up; never a step or an expected result [120].
- Who may see it: the test engineer writes it; the script that runs the eval reads it [120].

## The result of the hidden eval
- Facts: pass, fail, incomplete or skipped, and why; each scenario with its feature, criterion ids, page line and status; for a failed one, the step, what it does and what was seen, never the expected value; each untestable line with its reason; the lines left out where only the "Must never" lines ran [121].

## The result of the project's own tests
- Facts: pass, fail or incomplete, and why; the command; how it ended; its last words; how many passed, when the suite says [122].

## An auditor's answer
- Facts: its lens, mode, tools run, each check measured with its value and budget, what was not checked and why, and each finding with its severity, place, what, what it breaks, evidence and fix; the time it was handed in [123].
- Who may see it: its auditor and the script that decides the verdict; never another auditor [123].

## The QA verdict
- Facts: the issue; pass, fail, incomplete or skipped for each lens and overall, each with its reason; what was checked and what was not; the comment [124]; where code repositories are set, one verdict for each repository of the issue [319] (recommended, R92).
- Who may change it: only the script that decides it [124].
- States: decided -> posted as one comment on the pull request or the issue, or not posted with its reason [125].

## The approval of a QA verdict
- Facts: the person's words as typed, who and when, when the project turned the stop on; else that the stop was skipped [126].

## The record of a QA run
- Facts: the issue, the overall verdict, what the run read, each lens's verdict, where the verdict went, and what was left open [127]; at "summary" in the command's own words, with no limit [328].

## The way back of a QA failure (recommended, R28)
- Facts: for each failure, what the product does wrong as a symptom, the way back, and where it went: the developer, the product owner or the defect fix; never the line it guards, its id, the scenario or the check [129].
- Who may see it: the developer, only when the builder can fix it alone; else the product owner [129].

## The verdicts of earlier QA runs (recommended, R29)
- Facts: each run's verdict, kept beside the earlier ones and never written over; each scenario that passed before and fails now; each round's ways back [130].

## The flag on a build that read the eval (recommended, R30)
- Facts: the check of what each build was given, and a flag on each build session that read the eval [131].

## A run under load (recommended, R31)
- Facts: each number that names a load, its figure under that load, a pass or a fail; the load, how long it ran, the environment and its size, and its data; each number not measured, with its reason [132].
- Who may see it: never the builder [132].

## A walk by a person (recommended, R32)
- Facts: who walked, the surface, each step, the way it was walked, what was found at each step, a pass or a fail for each part, and each part not walked with its reason [133].
- Who may see it: never a part that builds the work [133].
## The evidence of merged work
- Facts: each fact numbered, with its kind (a commit, a task, a review or QA verdict line, a fix run line, a noticed or left-open line, an approval, a "To set up" item, a drifted doc, an owed line, the code and the tests the work changed [142]), its issue, where it came from and its words, with file and line when it came from a file [141]; the issues, the pull requests, the files changed, what is owed, the problems, whether the changelog has an unreleased part, and whether it is empty [134].
- Who may change it: only the script that collects it [134].

## A lesson
- Facts: its id, its issue, its one place (the project's context, a decision record or the changelog), what it is about (the design, the UX or the ways of working) [142], its rule, the evidence it cites; for the context its shelf, name, title, draft and the page it supersedes; for a decision record its decision, reasons, alternatives and what it affects; for the changelog its part, its line and its issue [135].
- States: drafted -> a context update waiting for a person -> written to the project's context, by the person's plain yes [136].
- Who may change it: the lessons analyst drafts it; only a script writes it to its place [136].

## The approval of the lessons
- Facts: the person's words as typed, who and when; or that the stop was skipped [137].

## A changelog line
- Facts: its part (Added, Changed, Deprecated, Removed, Fixed or Security), its words and its issue, under the unreleased changes [138].
- States: added; never changed or removed [138].

## The sign-off
- Facts: who, when, what was checked, their words, the QA verdict it rests on (with several repositories the worst, and each nobody checked [319]) and what that verdict did not check, the verdict it was given despite, what is still owed, and a fingerprint of what was posted [139].
- States: tried -> posted as one comment on the issue; or refused, with its reason [139].

## The record of a learning run
- Facts: the issues and pull requests, the stop and the person's reply, what it read and its problems, each lesson with where it went and its evidence, the changelog lines, the decision records drafted, the sign-off and what was left open [140].

## An answer moved up to the project's context (recommended, R33)
- Facts: the approved answer, the issue it came from, the person's yes or no, who and their words [143].
- States: approved in one issue's short-term context -> in the project's context, on a person's yes; or left where it is, with the no recorded [143].
- Who may change it: only a person moves it up [143].

## The plan of a business intent (recommended, R34, R35, R36)
- Facts: the work toward one business intent as a tree of its work items, each with its status (Not Started, In Progress, Now, Blocked, Done or Dropped); the plan's Status (Not Started, In Progress, Paused, Done or Dropped) and Direction (next, next in line, later, or none); its branch, or none; the plans it needs [151] [152] [153].
- States: each status and the direction change only when a person sets them in a session and says "approved"; an item whose own issue closed is put on that list as Done [152] [154].
- Who may change it: only a person; nothing works a status out from the work under it [152] [155].

## The view of one issue (printed, never kept)
- Facts: the issue's number, title and state, its product, each task and checkpoint with its tick, the last run of each command with a step left mid-way, the open questions, the pull request's number, state and review, the QA verdict and what it did not check, what a person approved, what is owed, what was not checked, where the rollback plan is, the next command, why and the row of the table, each note [144], and, where code repositories are set, for each one the issue needs its branch, its request and whether it landed (A60); the QA verdict is that of the one repository the view looks at (A68, Q50).
- Who may change it: nobody; it is printed and never kept [145].

## The view of all open work (printed, never kept)
- Facts: one row for each open issue with a branch or a plan: its number, title, open tasks or no plan, the last command run and when, and the next command [146].
- Who may change it: nobody; it is printed and never kept [145].

## The status of a command's run
- Facts: the command, the step it reached, whether evidence was off, and when it started [147]; at the close, done or incomplete with the run check's words [249].

## The name of a run record
- Facts: the command that ran and the time it ran [148].

## The product remembered for an issue
- Facts: the product's name [149].

## An open question of the work
- Facts: the question, its answer, and whether its decision was put off; or a bullet under the plan's Open questions [150].

## The install record
- Facts: the coding tool; each part laid, with its kind (command, skill or agent); each tool's folder; the instructions file written; the settings; the ignore files; the context tool and its guide; the check's result; each part of the person's kept beside, and where; each part retired; what the layout moved and left [156] [157].
- States: written whole by each install, after the earlier record is read for the parts it laid; a part the person had is noted at once [158] [159].
- Who may change it: only an install; uninstall reads it, takes out what it names and removes it last [160] [178].

## The installed version
- Facts: a release tag, or main with the start of its commit [161].
- States: written by each run of the public installer; the admin tool writes none [162] [163].

## The project's settings of Garura
- Facts: the project's name and type; where issues and pull requests live, with the host's owner, name and address; where Garura keeps its work; the depth; the evidence, decided to become one switch, on or off [258]; the checks; the screen flows; the model of each step of each role that thinks [164] [165]; the models of the test writer, the builder, the reviewers and the second code reviewer [250]; the person's stops, one switch per command, on or off [227]; the tries of a build and of a fix, the number under which a stopped agent is woken, and the merge style [251].
- States: written new by the first install; on a later install kept, with each setting it lacks added with its comment and default; written new again only when the person asks the admin tool to [164] [166].
- Who may change it: the person; an install only adds [164].

## The settings of a run
- Facts: the command; the depth and where it came from (what the person typed, the config or the default); each risky part with the word that made it risky; each part raised to standard and why; for each setting its value, who decided it (the team, the depth or the default), its value for each part and the most any part needs; what each setting the command uses comes to, and all of it in one plain line [252].
- States: written at the start of a run, and again each time a step of the run asks; the depth typed at the start is asked for again [253].
- Who may change it: only the command's scripts [253]; one changed by hand is named at the run's close (fn-prove-depth-kept).

## The project's instructions from Garura
- Facts: the project's rules for working with Garura, under the project's name [167].
- States: written as the project's instructions file when it has none; else, and on every upgrade, written beside it for the person to compare [168].

## A part the person had
- Facts: where it was, and where it is kept beside Garura's part [169].
- States: kept -> put back, by uninstall, or when Garura no longer lays a part in its place [169] [170]; it stays kept, and is named, when something else is in its place by now [179].

## The context tool's settings
- Facts: where short-term context, project context and the decision records are; Phoenix context's place on the machine and where it is downloaded from [171].
- States: written by the first install; kept on a re-install, with an older default place or address moved to today's [172].
- Who may change it: the person [172].

## The copy of Phoenix context on the machine
- Facts: the practice pages, at a version [173].
- States: downloaded by the first command that needs it; brought up to its source by an install's check when it is there (Q15) [173] [174]; brought up to its source once by a run's gathering that finds a page missing [193]; read only at its approved version [192]; never removed by uninstall [180].

## The parts moved aside
- Facts: each skill and agent of a Garura before the 11 commands, unchanged, in a folder no coding tool reads [175].
- Who may change it: the person, who deletes the folder when they miss nothing; uninstall leaves it [175] [181].

## The ignore rules of Garura's folder
- Facts: each issue's status, caches, each command's working folder, the agents' briefs and a run's decisions, which stay out of the project's history [176].
- States: written again by each install [177].

## The coding tool's machine-wide settings
- Facts: each settings file outside the project that an install for a coding tool wrote, named in the install record; an install for the coding tool supported today writes none [182] [183].
- States: kept by uninstall -> removed, only with the purge (Q17) [182].

## The pages an older install laid on the machine
- Facts: the practice pages an older install laid outside the project, and their place, named in its record [180].
- States: left as they are by every uninstall, also with the purge; Garura no longer reads them [180].

## What an uninstall did (printed, never kept)
- Facts: each part removed, or that would be in a dry run, with their count; each part put back or left kept; each machine-wide setting kept or purged; the older pages left [178] [179] [182].

## What a role was given
- Facts: the work, the project, the kinds and questions asked, the search, the topics and facts, and when; each section with its id, subject, heading, text as written, kind, the tier it came from, its version and whether it is a new decision; the open choices with their options, the conflicts, and the questions nothing answered [184] [185].
- States: one entry added for each request of the role that looked something up; never changed [186].
- Who may see it: the role, through what it holds; no lookup and no other role reads it [184] [187].

## The pages gathered for a run
- Facts: each page copied whole, with the tier, path, version and fingerprint it came from, who reads it, why, and whether the run must have it; each page no tier holds [188].
- States: a copy whose source did not change is left alone; a changed source or a copy changed by hand is written again; a fresh start takes away the copies the new list does not name [189].

## The list of what the context offers
- Facts: the kinds, the subjects of each and where each is from, the version of the context and when the list was made [190].
- States: made again when it is a day old; work already under way keeps the list it began with [191].

## A context update
- Facts: its id, by day and number; its issue; what is missing; its target tier (short-term or project) and place; the draft; where the draft came from (a person, the web, the model or the context); its sources; who asked and when; whether it blocks; who decided, their words, when, and where (a session or a review tool); the fingerprint its place had when it was raised [194] [195].
- States: waiting -> approved or rejected, by a person, once -> applied, written once [196].
- Who may see it: a person or a script that lists the updates; no lookup reads it [197] [198].

## An answer from outside
- Facts: the context update it is kept as, with the role, the question, the answer, its source (the web, the model or a person), each address opened, for a person's words who said them and what they replace, and the reason of a decision; its page holds the question, the answer and where it came from [199] [200].
- States: waiting -> approved, then written in its issue, or refused; a person's words are approved at once; an approval cut off before the writing shows as waiting [201] [202].
- Who may change it: only the command that asked the person approves or refuses it [203].

## An answer kept for the project
- Facts: the approved answer's page, with who approved it, when and its source, in the project's context, named by the answer and its issue [204].
- States: written; keeping it again writes the same page [205].
- Who may see it: every later issue's lookup, as a decision of the project [206].

## A decision record
- Facts: its id, by day and a number counted across every issue; its issue; the command; the question; the answer; who decided and when; each step, in order, with what was looked for, what was found, and its source (tier, file, first and last line, fingerprint, the exact text, its version and up to three lines around it); the context update it rests on, or none [207] [208] [209].
- States: kept once, one per line in its issue, never changed; a line that is not whole stops that issue's records until it is fixed or removed [210] [211].
- Who may see it: a person or a script that lists the issue's decisions; no lookup reads it [212] [213].

## A problem of a decision (sent, never kept)
- Facts: the decision record's id; no source, a source missing or a source changed; the step; its source as kept; what is wrong; the lines now and the lines around them, or none [214].

## Where a section came from (sent, never kept)
- Facts: the section's id, the role it was given to, what it says, when, its tier, file, version, lines and quote, the text of those lines now, and whether it is still there [215].

## What each role used, counted
- Facts: for each role, each page of Phoenix context and the number of finished works that used it; each work, by its issue and command, with the role, already counted [216] [217].
- States: a work and role are counted once, never again [217].
- Who may see it: a later search for that role; what is shared holds the counts alone, with no work and no project [218] [219].

## A rule offered to Phoenix context
- Facts: its id, its title, when it holds, what to do, because, what it decides, the pages of Phoenix context it points to, how it came about (an approved answer, a correction, a finding, the web or the model, with the day and each address, never who), the answer it was made of, the role that drafted it, whether it still needs a person's yes, its request's link, its attempt, and the reviewer's reason [220] [221].
- States: drafted -> submitted, by a submission -> approved when the reviewer merges it, or refused when the reviewer closes it or takes it away; refused -> drafted again [222] [223].
- Who may see it: the project's own list of its rules; no lookup and no role; the reviewer of Phoenix context sees a submitted one [224] [225].
- Who may change it: a person, a script or an agent drafts it; only a person or a script submits it [226].

## The page approved at a stop
- Facts: the page's text, its number of words, its fingerprint and the open questions it shows [228].
- States: drafted -> checked and kept; refused, with no page kept and an older one taken away; a new run of the command takes the old one away [228] [229].
- Who may change it: only the command's script keeps it; a page changed after the check approves nothing [230].

## An approval kept for the issue
- Facts: when, the command, who, and the person's words as typed, on one line [231].
- States: written once; moved from the work with no number into the issue's own file by /shape-work [231] [232].
- Who may see it: anyone who reads the issue's records, where it is committed; /merge-work, /view-work and /learn-work read it [231].

## The answer at a stop
- Facts: the switch and its value, when, and either the person's words, who and the fingerprint of the page they answered, or that the stop was skipped [233].
- Who may change it: only the command's script [233].

## A run of a command
- Facts: the command, when it started, when the run before it ended, the sessions that did it, the commit it began at, the tasks already ticked, the depth typed, the evidence setting, each stop's answer or skip, each optional step left out with why, and when it closed [234] [235].
- States: open -> closed, when the check finds it whole or finds a leak; an open run is gone on with at the next start; a start after it closed begins another [236] [237].
- Who may change it: only the command's scripts [234].

## An agent's brief and its label
- Facts: the brief's words; its label: the agent, the job, the task, the round, the depth, each input with what it is, each text with its fingerprint, the practice pages, the files kept back, and a fingerprint over the label and the brief [238].
- States: written once and never changed; one changed by hand is found [238].
- Who may see it: the agent it is for, and the run's check, which reads the label and never the words [238].

## A form an agent hands in
- Facts: its status (done, mid-job, needs-person or stopped), what it says, and as its role needs the decisions, findings, questions, notes, rules drafted, product, approval and assumptions; the role, the job, the brief, when, its number and the files changed since the brief [239] [240] [241].
- States: refused and kept for its correction, or taken; one handed in again from the same brief before anything came of it replaces the one before [240] [241].
- Who may see it: the command and the next step; no other agent [242].

## A file of a run
- Facts: a working file of the run (a brief, a handed-in form, a note, a draft, a saved output) in the issue's short-term context, or a run record (a proof, a log, the run's status, a review's result) in the issue's folder; never the hidden eval, though it lies among them [317] [318].
- States: made by one agent and written to by nobody else, so it is that agent's own; or not its own, once anyone else wrote to it [318].

## The run check's result (sent, and written into the status and the run record)
- Facts: done or incomplete; each step missing or out of order; each leak and whether leaks were checked, and why not; the warnings; each stop; each step left out; the depth; what each role was told; the evidence setting; what was turned off; and all of it in plain words [243].

## Who reads each setting (recommended, R61)
- Facts: for each setting, what it means and the command or tool that reads it [254].
- States: kept for Garura's source and for each project; checked again by each run of the check [254].

## A part's model and effort (recommended, R63)
- Facts: for each skill and each agent, the model and effort its maker named, and the model the team set, if any [255].
- Who may change it: the maker names the default; the team sets its own in the project's settings of Garura [255].

## A move of a part's model (recommended, R64)
- Facts: the part, the model it ran on, the model asked for, the person who asked, and the eval's result [256].
- States: asked -> landed when the eval passes, or left on its model when it fails [256].

## The model chosen for a step (recommended, R65)
- Facts: for each step of a run, the model and effort chosen by its job [257].

## A run record
- Facts: at summary, the command and the issue, the command's words, the depth, what was turned off, the check, whether the agents were checked, and what each role was told, whole, with no limit of words [328]; at full, the command's whole record with the depth, the practice pages or what each role was told, the decisions recorded and the run check, each once [244] [245].
- States: one for a run, written again at each check [244] [246].

## What a run used
- Facts: for each run, by when it started, the depth, the evidence setting and each start of an agent and the command itself: who, the job, the brief, started or woken, the model, the calls, tokens read, from the cache and written, seconds, an estimate in US dollars, what the context tool cost inside it, tokens written to hand in, characters shown, the context at the end, the largest and how many compactions; and the total [247].
- States: a run's entry is written again at each check; the project's counts and averages for each agent and command are worked out again from every run [248].
- Who may see it: a person who compares runs; nothing decides by it [247].

## An issue on the tracker
- Facts: its number, title, open or closed, body, address, labels and type; when asked for, its comments, each with its author, words, time and whether the author may write [259]. Locally, a file in the issue's own folder with the number, title, state, labels and type above the body, and a file of comments, oldest first [260].
- States: open -> closed, by a command; on GitHub with its reason, completed or not planned [261].
- Who may change it: a command, through the one client [262]; locally, also a person by hand [263].

## A pull request on the tracker
- Facts: its number, open, merged or closed, draft, title, body, address, head and base branches, head commit, whether it merges, merge commit, review and why an approval does not count, whether it comes from a fork, and its comments [264]. Locally also when it opened, the style it merged in, and the commit and command its checks passed for [265].
- States: open -> merged, by a merge at the checked head; open -> closed, on the host [266].
- Who may change it: a command, through the one client [262].

## The checks of a pull request (read, never kept on a host)
- Facts: pass, fail, pending or none, and each check with its state [267].

## The local tracker's ignore lines
- Facts: the issue file, the comments file and the pull request file of any issue, under one line naming them, in the repository's own ignore list [268].
- Who may change it: the product adds a missing line; a person may edit the list [268].

## The record of approved tracker writes (recommended, R69)
- Facts: each write a person approved in one session, in order, and for each whether it is made yet, with the issue it made [274].
- States: waiting -> made, one at a time; a run again after a stop goes on from the first one waiting [274].

## The meaning of each kind of work item (recommended, R73)
- Facts: each kind Garura files, such as Epic, Story, Bug, Chore or Spike, with its one agreed meaning [275].
- Who may see it: the team, when it sets up its project [275].

## The trackers of a project (recommended, R72)
- Facts: the tracker that holds the business intents, and the tracker that holds the work, which may differ [276].
- Who may change it: a team lead, in the project's settings (A9) [276].

## The repositories of the code (recommended, R85)
- Facts: for each, its name, its folder as seen from the home, its address, where its requests open, its base branch, and what to run once in a new copy; the last two may be left out [307]. With no base, its host is asked (A52). Its address holds no login (A56).
- Who may change it: a team lead, in the project's settings (A9) [307].

## The yes to a set-up command (recommended, R87)
- Facts: the repository and which line the person said yes to; kept on that machine only [316].
- States: given -> asked again, when the line changes [316].
- Who may change it: a developer, by their yes (A54).

## The repositories of a product (recommended, R85)
- Facts: the names its model lists, each the same as in the settings; no folder and no host [315] (A49).

## The copy of an executor (recommended, R87)
- Facts: the issue, the repository, its branch, the files of the code, whether its set-up command ended well, and what the set-up made, so that a later change to it shows (A53, A55); kept on this machine and out of the home's history [308].
- States: made at the executor's start -> removed with its branch at once when its work landed, also while another repository of the issue waits (A71, Q51); kept when it holds unsaved or unpushed work [309] or a file nobody can make again (A55), or when the last repository landed and the issue could not be closed yet [321].

## What landed, laid out to be checked (recommended, R92)
- Facts: the issue, the repository and the files as they landed; on this machine only [319].
- States: laid out when the copy is gone and a check starts -> gone when the check ends [319].

## An issue's part in one repository (recommended, R87, R90)
- Facts: the repository, the branch, its base, where the work started, its commits, its request and its landing; no folder of anyone's machine [310].
- States: needed -> landed, by the merge; landed -> open again, by a later commit, on a new branch from the base when the old one is gone (A57). The issue is done when every part has landed [311].
- Who may change it: only the commands' scripts, in the home (A39).

## The session of an executor (recommended, R87, R88)
- Facts: which session works on which issue and repository, and the changes a run left uncommitted; kept on this machine only [312].

## The records of an executor (recommended, R88)
- Facts: the working files and the record of its run, named by its repository, committed in the home (A46, A47).
## The phases and their tasks (asked for, R80)
- Facts: the six phases in their order, the commands of each, its usual tasks, and what else the work may bring up; the short name of each command's steps, and which steps are housekeeping [292] [293].
- Who may change it: the people who build Garura, in one file of the panel; each command's own steps are read each time, so a step added there shows in the command's own words [292] [294].

The phases [293]:

| Phase | Commands | Usual tasks | Found while working |
|---|---|---|---|
| 1. Product: what is wanted | /specify-product, its start | Open the issue. Keep what the person gave, word for word. | Each interview question. The choice between options, when it is still an idea. The yes to the restated need. |
| 2. Spec: what the product must do | /specify-product | Research the subject. Write the needs. Write the capabilities and features. Write the data. Fresh eyes compare it with what was given. Yes to the model. Yes to the features. | One task per capability. One yes per capability's features. Each open question. Fixing what fresh eyes found. |
| 3. Design: how it looks, and how it is built | /design-ux, /design-tech | Screens: design them, fresh eyes check them, draw the pages to click through, yes. Technical: settle what is still open, write the design, set the quality bar, record the decisions that are hard to undo, fresh eyes check it, yes. | One task per flow. One per open area, such as data or sign-in. One per decision record. |
| 4. Code: built, reviewed and merged | /shape-work, /build-work, /fix-work, /review-work, /merge-work | Plan: cut the branch, commit the model and the design, split the work into tasks, fresh eyes check the plan, write the hidden tests, yes. Build: the tasks of the plan, then all tests and the quality bar. Review: open the pull request, the reviews, the verdict. Merge: commit what is left, write the rollback plan, yes, merge, clean up. | Each build task and checkpoint, with its size. Each finding that must be fixed. Each review the session started itself [308]. |
| | /fix-work, in place of plan and build | Find the cause. Yes to the cause. Write the failing test. Fix the cause. Run the checks. Commit. | A question when the cause needs a decision. |
| 5. Validate: does it do what was promised | /validate-work | Choose the checks. Give the verdict. | One task per check that applies: hidden tests, performance, accessibility, security. Each failure to fix. |
| 6. Run: in use, signed off, learned from | /learn-work | Ship it (no command yet, so a person says when it is done). Collect what happened. Draft the lessons. Yes to the lessons. Save them. The sign-off. | Each decision record. A change of the product model. |

The second Code row takes the place of plan and build for a bug. Shipping has no command yet, so a person says when it is done [293].

The steps of each command as they stand today, by their short names; housekeeping shows only when it fails [295]:

| Command | Step: what the panel calls it | Housekeeping |
|---|---|---|
| /specify-product | input: Keep what you gave. model: Write the needs, features and data. map: Map what the product does today. map-stop: Your yes to the map. capabilities: Write each capability. review, second-review: Fresh eyes. stop: Your yes to the model. features: Your yes to the features. | check, record |
| /design-ux | design: Design the screens. no-surface: Say why there is no screen. flows: Write each flow. wires: Draw the screens in text. review, second-review: Fresh eyes. pages-to-open: Draw the pages to click through. stop: Your yes to the screens. | fingerprint, check, record |
| /design-tech | design: Write the technical design. bar: Set the quality bar. review, second-review: Fresh eyes. stop: Your yes to the design. | fingerprint, check, record |
| /shape-work | docs: Commit the model and the design. plan: Split the work into tasks. review, second-review: Fresh eyes. eval: Write the hidden tests. stop: Your yes to the plan. | snapshot, guard, check, mark, record |
| /build-work | stop: Your yes to build them all. Inside each task: approach, doubt, second-doubt, risky-yes, red or light-red (tests), code or light-green (code), setup, guard and outside (checks), commit. bar, full-suite: Tests and quality bar. | tasks, record |
| /fix-work | report: The report, word for word. analysis, guard-analysis: Find the cause. approach, doubt, second-doubt: Plan a risky fix. risky-yes, stop: Your yes. red, light-red, guard: Write the failing test. fix, light-green: Fix the cause. restore: Put the quality bar back. scope, floor, suite, full-suite: Run the checks. | finding, freeze, record |
| /review-work | accept: Record what you accepted. pull-request: Open the pull request. review: Code review. more-reviewers: Security and test reviews. second-reviewer: Second code review. verdict: Give the verdict. stop: Your look at the verdict. post: Post the verdict. | precheck, body, inputs, scripts, guard, record |
| /merge-work | changelog: Write the changelog line [305]. files: Commit what is left. files-yes: Your word on files nobody can place. review: the Review part. ready: Check that it is ready. plan: Write the rollback plan. stop: Your yes to the merge. accept: Record what you accepted. merge: Merge. clean-after: Clean up. | clean, need, record |
| /validate-work | plan: Choose the checks. functional: Hidden tests. own-tests: The project's own tests. performance, accessibility, security: one task each. verdict: Give the verdict. stop: Your look at the verdict. post: Post the verdict. | names, record |
| /learn-work | collect: Collect what happened. lessons: Draft the lessons. judge: Judge what is worth learning. judge-model: Ask what the product model needs. stop: Your yes to what is learned. write: Save the lessons. decisions: Draft the decision records. model: Put the product model right. uat: Your sign-off [305]. | check, record |

Six tasks have no step in a command; each is done when what it leaves is there [296]:
- Open the issue: the issue exists.
- Cut the branch: the branch exists.
- Research the subject: the research an agent asked for is on file.
- Settle what is still open in the design: the open areas are on the page that asks about them.
- Record the decisions that are hard to undo: the records are in their folder.
- Commit a fix: the fix has its commit.

## The executor's notes of an issue (asked for, R80)
- Facts: the kind of work, feature or bug; each of the six phases with its state, and whether the agent or the person named it; each task with its state, who it waits on, and when it started and ended; the tasks the agent wrote down [278] [279].
- States: a phase or a task is planned, in progress, done, blocked by the person or by other work, will be blocked, left out, or to check again; only a phase is not needed or skipped [280].
- Who may change it: the panel; the person by naming the phase; no command reads it, and it stays out of git [279] [281].

## The orchestrator's list and notes (asked for, R81, R84)
- Facts: for each project, the work in Next and Later in its order, and the work handed out until it has landed [304]; each with its issue, its home (one capability and one intent), its group, how badly it hurts and its blast radius, each with whose word it is, the reporter's, the session's or the person's [301], and whether the person pinned its group [299], the session it was handed to and, where code repositories are set, the repository it has there [320], what it waits for [302] and why [307], its brief, and each page it made untrue [302]; how badly each report shown hurts [301]; the project's checks, and each standing yes, quoted, with the one kind of write it covers [303]; the person's own words and the session ids [283] [284].
- States: a piece of work is later or next, then with a session, waiting on the person or for other work it is built on, then landed, and out of the list [285] [307]; what Drift still names stays noted [302]. The list starts empty, and is no source for what runs, what was reported or what is done [304]. Queued in the tree of Now, it has no session yet [302]. It moves on the person's word in the chat, or by a command they run [302]. A standing yes holds until the person takes it back (A35).
- Who may change it: the session with the panel; the panel itself writes nothing else [282]; kept outside the repository, in the person's own profile [284].

## What the panel reads for Now and Done lately (asked for, R81)
- Facts: for Now, the project's other sessions at work, each with its name, its issues, the question it asks (A36) and each review it runs, with who reviews and since when [308]; for Done lately, the tracker's closed issues, the merged work and the finished sessions (A37, A38) [304].
- Who may change it: nobody in the panel; it is read each time and kept nowhere [282] [304].

## The rule of Next (asked for, R83)
- Facts: how the work to come is grouped and in which order the groups stand; Garura's own rule, or the project's page in place of it (Q35) [300].
- The page: `work-intelligence/next-work.md`, with a list of how to group, the most in a group, what stands alone, the words for harm with the worst first, and the questions of the order; a line nobody understands makes the whole page not count [306].
- Who may change it: the project's team, on a page of the project's own context, on its work intelligence shelf [300].

## What an issue serves (asked for, R81, R84)
- Facts: the product and the features the issue is about, or the capability or the intent when there is no feature yet, as one line in the issue [288].
- Who may change it: whoever files the issue; the session that runs the project's work, on the person's yes [288] [302]; the panel only reads it [282].

## A report (asked for, R81)
- Facts: an open issue, read from the project's tracker through Garura's one tracker client [304], that no session has and that stands in neither Next nor Later (A25) [298], and how badly it hurts: it is red when it stops a person's work, whatever its priority [301].
- States: reported -> later or next, only on the person's word in the chat [301].
- Who may change it: nobody in the panel, which reads it from the tracker [282]; how badly it hurts the person may correct in the chat, and the list keeps their word [301].

## A line of Drift (asked for, R81)
- Facts: the piece of work that landed, and the part the model lacks or each page the work made untrue [290].
- States: in, when the work lands -> out, when the model holds every named part or each noted page was changed after the landing [290].
- Who may change it: nobody by hand [291]. The panel works it out at each look from the landed work, the pages noted in the orchestrator's list and the model, and it is kept nowhere else [282].

## Sources
- Checked against: garura 025280d38acb23c0ac5fc551b6cdb2e9e61ebd1e
- [1] code: garura:core/components/commands/specify-product/scripts/set_stage.py:17-20
- [2] code: garura:core/components/skills/author-product-spec/SKILL.md:199-212
- [3] code: garura:core/components/agents/product-manager.md:87
- [4] code: garura:core/components/skills/author-product-spec/SKILL.md:59-62
- [5] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:44-49
- [6] code: garura:core/components/commands/specify-product/scripts/set_stage.py:111-151
- [7] code: garura:core/components/commands/specify-product/scripts/from_code.py:30-39
- [8] code: garura:core/components/commands/specify-product/scripts/from_code.py:671-691
- [9] code: garura:core/components/commands/specify-product/scripts/from_code.py:652-661
- [10] code: garura:core/components/commands/design-ux/scripts/build_screens.py:8-58
- [11] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:298-343
- [12] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:721-751
- [13] code: garura:core/components/skills/author-ux-design/SKILL.md:93-113
- [14] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:565-585
- [15] code: garura:core/components/skills/author-ux-design/SKILL.md:213-226
- [16] code: garura:core/components/skills/author-ux-design/SKILL.md:47-49
- [17] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1037-1088
- [18] code: garura:core/components/commands/design-ux/SKILL.md:89-91
- [19] person: Q3
- [20] code: garura:core/components/skills/author-tech-design/SKILL.md:57-82
- [21] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:571-587
- [22] code: garura:core/components/skills/author-quality-floor/SKILL.md:103-156
- [23] code: garura:core/components/skills/author-quality-floor/SKILL.md:34-37
- [24] code: garura:core/components/skills/author-decision/scripts/adr.py:32-38
- [25] code: garura:core/components/skills/author-decision/SKILL.md:44-67
- [26] code: garura:core/components/skills/author-decision/scripts/adr.py:353-384
- [27] code: garura:core/components/skills/author-decision/scripts/adr.py:299-348
- [28] code: garura:core/components/agents/tech-lead.md:66
- [29] code: garura:core/components/skills/author-decision/scripts/adr.py:140-163
- [30] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:100-104
- [31] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:181-197
- [32] code: garura:core/components/commands/shape-work/SKILL.md:38-42
- [33] code: garura:core/components/commands/_shared/tasks.py:1-50
- [34] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:546-577
- [35] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:267-302
- [36] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:391-476
- [37] code: garura:core/components/agents/eval-engineer.md:48
- [38] code: garura:core/components/commands/_shared/agent_limits.yaml:82-86
- [39] code: garura:core/components/commands/shape-work/SKILL.md:102-104
- [40] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:9
- [41] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:10
- [42] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:14
- [43] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:16
- [44] document: answers-c4-q5-2026-12-16.md:1
- [45] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/write-work-evals/fn-add-eval-steps/feature.md:5
- [46] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/write-work-evals/fn-add-eval-steps/feature.md:23-24
- [47] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/write-work-evals/fn-add-eval-steps/feature.md:9
- [48] code: garura:core/components/commands/build-work/scripts/stage_task.py:16-17
- [49] code: garura:core/components/commands/build-work/scripts/task_step.py:117-129
- [50] code: garura:core/components/commands/build-work/scripts/run_checks.py:443-454
- [51] code: garura:core/components/commands/build-work/scripts/outside_checks.py:22-24
- [52] code: garura:core/components/commands/_shared/floor_guard.py:30-37
- [53] code: garura:core/components/commands/_shared/doubt-check.md:9-14
- [54] code: garura:core/components/commands/_shared/doubt.py:169-182
- [55] code: garura:core/components/commands/build-work/SKILL.md:106-107
- [56] code: garura:core/components/commands/build-work/scripts/task_step.py:250-253
- [57] code: garura:core/components/commands/build-work/SKILL.md:34-38
- [58] document: answers-c5-2026-12-17.md:1
- [59] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:7-10
- [60] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:11-13
- [61] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:14
- [62] code: garura:core/components/commands/fix-work/SKILL.md:47
- [63] code: garura:core/components/commands/fix-work/scripts/findings.py:15-18
- [64] code: garura:core/components/commands/fix-work/SKILL.md:44-46
- [65] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:16-36
- [66] code: garura:core/components/commands/fix-work/SKILL.md:85-87
- [67] code: garura:core/components/commands/fix-work/scripts/run_tests.py:14-18
- [68] code: garura:core/components/commands/fix-work/scripts/check_scope.py:12-13
- [69] code: garura:core/components/commands/fix-work/scripts/guard_check.py:11-22
- [70] code: garura:core/components/commands/fix-work/scripts/restore_bar.py:22-24
- [71] code: garura:core/components/commands/fix-work/scripts/fix_run.py:23-25
- [72] code: garura:core/components/commands/fix-work/reference/findings.md:72-75
- [73] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-understand-defect/feature.md:8
- [74] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-fix-defect-code/feature.md:16-19
- [75] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:15
- [76] code: garura:core/components/skills/open-pr/scripts/open_pr.py:8-18
- [77] code: garura:core/components/commands/review-work/scripts/pr_body.py:17-18
- [78] history: garura:a6d0b21f:core/components/commands/review-work/SKILL.md:146-150
- [79] code: garura:core/components/commands/review-work/scripts/self_review.py:7-25
- [80] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:12-33
- [81] code: garura:core/components/commands/review-work/scripts/merge_findings.py:24-34
- [82] code: garura:core/components/commands/review-work/scripts/review_run.py:13-17
- [83] code: garura:core/components/commands/review-work/scripts/merge_findings.py:59-64
- [84] code: garura:core/components/commands/review-work/scripts/merge_findings.py:568-578
- [85] code: garura:core/components/commands/_shared/accept_findings.py:19-21
- [86] code: garura:core/components/commands/review-work/scripts/merge_findings.py:806-809
- [87] code: garura:core/components/commands/review-work/SKILL.md:101-103
- [88] code: garura:core/components/commands/review-work/scripts/merge_findings.py:641-709
- [89] code: garura:core/components/commands/review-work/scripts/merge_findings.py:66-69
- [90] code: garura:core/components/commands/review-work/SKILL.md:105-110
- [91] code: garura:core/components/commands/_shared/accept_findings.py:19-21
- [92] code: garura:core/components/commands/_shared/review_record.py:126-144
- [93] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-check-whole-built-work/feature.md:29
- [94] document: statement-2026-12-17-c7.md:3
- [95] document: statement-2026-12-17-c7.md:5
- [96] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:11
- [97] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:12
- [98] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:12
- [99] document: statement-2026-12-17-c7.md:7
- [100] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:8
- [101] person: Q8
- [102] code: garura:core/components/commands/merge-work/scripts/left_behind.py:12-22
- [103] code: garura:core/components/commands/merge-work/reference/left-behind.md:7-25
- [104] code: garura:core/components/commands/merge-work/scripts/left_behind.py:23-28
- [105] code: garura:core/components/commands/merge-work/scripts/ready_check.py:174-176
- [106] code: garura:core/components/commands/merge-work/SKILL.md:93-94
- [107] code: garura:core/components/commands/merge-work/scripts/merge_run.py:474-488
- [108] code: garura:core/components/commands/merge-work/scripts/merge_run.py:367-428
- [109] code: garura:core/components/commands/_shared/rollback.py:311-332
- [110] code: garura:core/components/commands/merge-work/scripts/merge_run.py:36-38
- [111] document: garura:core/components/commands/merge-work/reference/ice.md:56
- [112] code: garura:core/components/commands/merge-work/SKILL.md:117-125
- [113] code: garura:core/config.yaml:126-127
- [114] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:24
- [115] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:21-24
- [116] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:31
- [117] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:11
- [118] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:14
- [119] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:106-167
- [120] code: garura:core/components/commands/validate-work/SKILL.md:48-53
- [121] code: garura:core/components/commands/validate-work/scripts/run_eval.py:359-410
- [122] code: garura:core/components/commands/validate-work/scripts/own_tests.py:15-17
- [123] code: garura:core/components/commands/validate-work/scripts/lens_run.py:55-80
- [124] code: garura:core/components/commands/validate-work/scripts/verdict.py:211-216
- [125] code: garura:core/components/commands/validate-work/scripts/verdict.py:263-288
- [126] code: garura:core/components/commands/validate-work/SKILL.md:100-106
- [127] code: garura:core/components/commands/validate-work/scripts/verdict.py:293-317
- [128] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:115-116
- [129] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-send-handoff-plan/feature.md:24-31
- [130] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-rerun-evals/feature.md:26-27
- [131] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:27
- [132] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/fn-test-under-load/feature.md:30-39
- [133] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-accessibility/fn-walk-with-keyboard-and-screen-reader/feature.md:12-14
- [134] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:340-351
- [135] code: garura:core/components/commands/learn-work/scripts/lessons.py:19-24
- [136] code: garura:core/components/commands/learn-work/scripts/lessons.py:274-311
- [137] code: garura:core/components/commands/learn-work/scripts/lessons.py:205-211
- [138] code: garura:core/components/commands/merge-work/scripts/changelog.py:22-27
- [139] code: garura:core/components/commands/learn-work/scripts/record_uat.py:157-197
- [140] code: garura:core/components/commands/learn-work/scripts/lessons.py:458-507
- [141] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:89-95
- [142] person: statement-2026-12-17-c10.md:1
- [143] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:23-34
- [144] code: garura:core/components/commands/view-work/scripts/view.py:350-360
- [145] document: garura:core/components/commands/view-work/reference/ice.md:9
- [146] code: garura:core/components/commands/view-work/scripts/view.py:475-487
- [147] code: garura:core/components/commands/view-work/scripts/view.py:271-282
- [148] code: garura:core/components/commands/view-work/scripts/view.py:144-151
- [149] code: garura:core/components/commands/_shared/places.py:143-152
- [150] code: garura:core/components/commands/view-work/scripts/view.py:124-141
- [151] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:8
- [152] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:9
- [153] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:10
- [154] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:25
- [155] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/orchestrate-agent-work/capability.md:79
- [156] code: garura:core/components/plays/install-garura/SKILL.md:72-75
- [157] code: garura:core/components/plays/install-garura/scripts/install.py:285-300
- [158] code: garura:core/components/plays/install-garura/scripts/install.py:481-490
- [159] code: garura:core/components/plays/install-garura/scripts/persons_files.py:163-166
- [160] code: garura:core/components/plays/install-garura/SKILL.md:185-190
- [161] code: garura:installer/install.sh:92-100
- [162] code: garura:installer/install.sh:501-504
- [163] code: garura:core/components/plays/install-garura/scripts/install.py:445-452
- [164] code: garura:core/components/plays/install-garura/scripts/config_system.py:7-14
- [165] code: garura:core/components/plays/install-garura/scripts/install.py:171-204
- [166] code: garura:core/components/plays/install-garura/scripts/install.py:313-320
- [167] code: garura:core/components/plays/install-garura/scripts/install.py:336-342
- [168] code: garura:installer/install.sh:216-221
- [169] code: garura:core/components/plays/install-garura/scripts/persons_files.py:4-7
- [170] code: garura:core/components/plays/install-garura/scripts/install.py:486-489
- [171] code: garura:core/components/plays/install-garura/SKILL.md:89-99
- [172] code: garura:core/components/plays/install-garura/SKILL.md:98-104
- [173] code: garura:core/components/plays/install-garura/SKILL.md:113-115
- [174] code: garura:core/components/plays/install-garura/scripts/context_system.py:337-342
- [175] code: garura:core/components/plays/install-garura/scripts/earlier_parts.py:4-8
- [176] code: garura:core/components/plays/install-garura/scripts/install.py:228-249
- [177] code: garura:installer/install.sh:355-359
- [178] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:183-208
- [179] code: garura:core/components/plays/install-garura/scripts/persons_files.py:131-147
- [180] code: garura:core/components/plays/uninstall-garura/SKILL.md:61-65
- [181] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:210-227
- [182] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:166-173
- [183] code: garura:core/components/plays/install-garura/scripts/adapters/claude.py:132-134
- [184] code: garura:core/tools/context/asking.py:18-20
- [185] code: garura:core/tools/context/asking.py:125-144
- [186] code: garura:core/tools/context/asking.py:190-198
- [187] test: garura:core/tools/context/test_finder.py:545-548
- [188] code: garura:core/tools/context/gathered.py:5-9
- [189] code: garura:core/tools/context/gathered.py:114-122
- [190] code: garura:core/tools/context/asking.py:214-223
- [191] test: garura:core/tools/context/test_finder.py:607-621
- [192] code: garura:core/tools/context/pull.py:8-10
- [193] code: garura:core/tools/context/context.py:608-612
- [194] code: garura:core/tools/context/updates.py:126-134
- [195] code: garura:core/tools/context/updates.py:105-109
- [196] code: garura:core/tools/context/updates.py:141-173
- [197] code: garura:core/tools/context/updates.py:138-139
- [198] document: garura:core/tools/context/GUIDE.md:56
- [199] code: garura:core/tools/context/learning.py:68-72
- [200] code: garura:core/tools/context/learning.py:40-45
- [201] code: garura:core/tools/context/learning.py:35
- [202] code: garura:core/tools/context/learning.py:73-74
- [203] code: garura:core/tools/context/learning.py:9-10
- [204] code: garura:core/tools/context/learning.py:124-129
- [205] test: garura:core/tools/context/test_learning.py:353-362
- [206] code: garura:core/tools/context/library.py:359-362
- [207] code: garura:core/tools/context/citations.py:177-182
- [208] code: garura:core/tools/context/citations.py:99-109
- [209] code: garura:core/tools/context/citations.py:162-164
- [210] code: garura:core/tools/context/citations.py:14-15
- [211] code: garura:core/tools/context/citations.py:92-95
- [212] code: garura:core/tools/context/citations.py:189-191
- [213] code: garura:core/tools/context/context.py:336-348
- [214] code: garura:core/tools/context/citations.py:193-204
- [215] code: garura:core/tools/context/asking.py:266-280
- [216] code: garura:core/tools/context/asking.py:256-263
- [217] code: garura:core/tools/context/search.py:383-393
- [218] code: garura:core/tools/context/search.py:575-577
- [219] code: garura:core/tools/context/search.py:398-400
- [220] code: garura:core/tools/context/learning.py:183-189
- [221] code: garura:core/tools/context/learning.py:204
- [222] code: garura:core/tools/context/learning.py:202-203
- [223] code: garura:core/tools/context/submissions.py:106-124
- [224] code: garura:core/tools/context/learning.py:18-19
- [225] code: garura:core/tools/context/submissions.py:10-12
- [226] code: garura:core/components/commands/_shared/handoff.py:106
- [227] code: garura:core/config.yaml:116-129
- [228] code: garura:core/components/commands/_shared/stop_page.py:59-61
- [229] code: garura:core/components/commands/_shared/run_check.py:390-392
- [230] code: garura:core/components/commands/_shared/stop_page.py:264-274
- [231] code: garura:core/components/commands/_shared/approvals.py:1-10
- [232] code: garura:core/components/commands/_shared/approvals.py:59-68
- [233] code: garura:core/components/commands/_shared/run_check.py:526-532
- [234] code: garura:core/components/commands/_shared/run_check.py:386-388
- [235] code: garura:core/components/commands/_shared/run_check.py:396-403
- [236] code: garura:core/components/commands/_shared/run_check.py:381-385
- [237] code: garura:core/components/commands/_shared/run_check.py:1143-1146
- [238] code: garura:core/components/commands/_shared/agent_brief.py:39-43
- [239] code: garura:core/components/commands/_shared/handoff-schema.json:1-12
- [240] code: garura:core/components/commands/_shared/handoff.py:862-863
- [241] code: garura:core/components/commands/_shared/handoff.py:884-893
- [242] code: garura:core/components/commands/_shared/agent_limits.yaml:45-47
- [243] code: garura:core/components/commands/_shared/run_check.py:1086-1090
- [244] code: garura:core/components/commands/_shared/run_check.py:1160-1187
- [245] code: garura:core/components/commands/_shared/run_check.py:1148-1157
- [246] code: garura:core/components/commands/_shared/run_check.py:1150
- [247] code: garura:core/components/commands/_shared/usage.py:1-27
- [248] code: garura:core/components/commands/_shared/usage.py:205-229
- [249] code: garura:core/components/commands/_shared/run_check.py:1137-1142
- [250] code: garura:core/config.yaml:151-154
- [251] code: garura:core/config.yaml:156-169
- [252] code: garura:core/components/commands/_shared/depth.py:22-31
- [253] code: garura:core/components/commands/_shared/depth.py:430-442
- [254] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/settings/capability.md:46
- [255] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:31
- [256] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:34
- [257] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:35
- [258] person: statement-2026-12-21-c20.md:1
- [259] code: garura:core/components/commands/_shared/tracker.py:37-38
- [260] code: garura:core/components/commands/_shared/local_tracker.py:7-9
- [261] code: garura:core/components/commands/_shared/tracker.py:440-453
- [262] code: garura:core/components/commands/_shared/tracker.py:5-6
- [263] code: garura:core/components/commands/_shared/local_tracker.py:194-207
- [264] code: garura:core/components/commands/_shared/tracker.py:39-43
- [265] code: garura:core/components/commands/_shared/local_tracker.py:333-402
- [266] code: garura:core/components/commands/_shared/tracker.py:642-659
- [267] code: garura:core/components/commands/_shared/tracker.py:50
- [268] code: garura:core/components/commands/_shared/local_tracker.py:150-167
- [274] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:30
- [275] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:35
- [276] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:6
- [277] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:32
- [307] document: design-2026-12-24-code-apart.md:14-23
- [308] document: design-2026-12-24-code-apart.md:33
- [309] document: design-2026-12-24-code-apart.md:12
- [310] document: design-2026-12-24-code-apart.md:35
- [311] document: design-2026-12-24-code-apart.md:44
- [312] document: design-2026-12-24-code-apart.md:36
- [313] document: design-2026-12-24-code-apart.md:80-83
- [314] document: design-2026-12-24-code-apart.md:38-40
- [315] document: design-2026-12-24-code-apart.md:24-25
- [316] document: statement-2026-12-25-what-the-reviews-settled.md:6-7
- [317] person: statement-2026-12-25.md:7
- [318] person: statement-2026-12-25.md:18
- [319] person: statement-2026-12-25.md:13
- [320] person: statement-2026-12-25.md:17
- [321] person: statement-2026-12-25.md:12
- [322] person: statement-2026-12-25.md:10
- [323] person: statement-2026-12-25-approved-risk.md:6, 13-17
- [324] person: statement-2026-12-25-approved-risk.md:19
- [325] person: statement-2026-12-25-approved-risk.md:9, 12, 20
- [326] person: statement-2026-12-25-approved-risk.md:17-18, 21
- [327] code: garura:core/components/commands/build-work/SKILL.md:75-78, garura:core/components/commands/fix-work/SKILL.md:69-75
- [278] document: view-executor-definition-and-design.md:275-278
- [279] document: view-executor-definition-and-design.md:72-73
- [280] document: view-executor-definition-and-design.md:102-115
- [281] document: view-executor-definition-and-design.md:275-276
- [282] person: statement-2026-12-24-panels.md:1
- [283] document: view-executor-definition-and-design.md:534
- [284] document: view-executor-definition-and-design.md:533-535
- [285] document: view-executor-definition-and-design.md:427-433
- [288] document: view-executor-definition-and-design.md:467-472
- [290] document: view-executor-definition-and-design.md:495-499
- [291] document: view-executor-definition-and-design.md:501-502
- [292] document: view-executor-definition-and-design.md:281-282
- [293] document: view-executor-definition-and-design.md:79-94
- [294] document: view-executor-definition-and-design.md:99-100
- [295] document: view-executor-definition-and-design.md:594-608
- [296] document: view-executor-definition-and-design.md:610-612
- [298] document: view-executor-definition-and-design.md:416, 440
- [299] person: statement-2026-12-24-next.md:5-14
- [300] person: statement-2026-12-24-next.md:18
- [301] person: interview-2026-12-24.md:1
- [302] person: statement-2026-12-24-review.md:1
- [303] document: view-executor-definition-and-design.md:383-384
- [304] person: statement-2026-12-24-parts.md:1
- [305] code: garura:core/components/panels/garura-panels/phases.yaml:108-148
- [306] code: garura:core/components/commands/view-orchestrator/scripts/work_list.py:28-36
- [307] person: statement-2026-12-25-who-does-what.md:14
- [308] person: statement-2026-12-25-who-does-what.md:15
- [317] code: garura:core/components/commands/_shared/agent_limits.yaml:24-47
- [318] person: statement-2026-12-25-own-files.md:4-5
- [328] person: statement-2026-12-28.md:4

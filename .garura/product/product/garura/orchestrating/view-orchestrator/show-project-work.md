# Feature: Show all of a project's work in one panel

Recommended: R81, from a document

Serves: bi-49   ·   Stage: confirmed - 2027-01-02

## Intent
A person who types /view-orchestrator sees all of a project's work across its sessions in one panel, what runs now and for which business intent, what waits on them, what is finished, what was reported and which finished work nobody has learned from yet [74]; they can open any piece of work and get the whole of it without going to its session [19], and the panel changes none of that work [1] [2] [3] [4].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [5].
- Depends on: A14, A16, A17, A24, A25, A31, A32, A36.
- Read first: bi-49; the capability's rules; Group and order the work that comes next; Set up a project's work the first time.
- Out of scope: starting, checking and merging work [2]; the order of the work that comes next; the tasks inside a piece of work; answering its question, which the person does in the session that asks; writing in an issue what it serves (fn-follow-work-until-landed) [6]; putting the model right; the executor's notes of an issue.

## Expectation
- What the person sees and enters:
  - /view-orchestrator; then the side panel with Now, Drift, Next, Done lately, Reported lately and Later, each with its count [7] [8].
  - Under "Now (2), 1 waiting on you": each business intent with the issues that serve it side by side, and below an issue what waits on it [9]; each piece in its colour, and under it the question it asks or what it does [10] [11].
  - On each issue's line, three letters: I for intent, C for capability, F for feature, green when the model holds that part and red when it does not [12].
  - Under "Drift", in red [14], with a title that says "finished, not learned from yet, needs /learn-work" [75]: each such issue, by what it is about [13] and its number [76].
  - In the chat, what to leave for Later [16].
  - Enter on a piece of work; then its business intent, the whole question it asks, the session's name, what waits for it, a review that runs [17], and its phase with the count, such as "Code, 4 of 11" [18] [19].
  - The list and the notes as they were left [20].
- When it is refused:
  - Open the orchestrator panel > the session does a piece of work
  - Show the project's work > an issue is not found
  - Set the start date for Drift > it is not a day
- What the product keeps:
  - One list and one page of notes for each project, outside the repository [21]: the work in Next and Later in its order, which session got what was handed out, the person's own words, the project's checks and standing yeses [6], and the session ids [22] [23].
  - In that list, what is left for later and each report's harm [22] [16].
  - Nothing for Drift: each look works it out from the folders of the issues [77] [78] and the start date in the project's settings [79].
- What it sends: nothing.
- Rules:

  **Opening the panel**
  - Now, Reported lately and Done lately fill at once, before anything is asked [24].
  - It checks the list against the branches, the sessions and the issues [21].
  - With no list yet, the first set-up proposes an order for Next [6].
  - A session has the orchestrator panel or the executor panel, never both; opening one never opens the other [25] (A16).

  **The list and the notes, in the person's own profile**
  - The list is no source for Now, Reported lately or Done lately [24], nor for Drift [80].
  - The panel writes only its list and its notes; no command's file, issue or part of the project is changed [2].
  - The list and the notes of the person's local orchestrator carry over as they are [26].
  - The person's local panel is retired once Garura's orchestrator works, which one real piece of work shows from its brief to its landing [27]; the local command that runs the work, only when running a project's work does its work too [6]. Each goes on the person's yes [27].

  **The work of now, under the intent it serves**
  - Now holds the project's other sessions at work, read from them, not from the list [24].
  - An issue stands under the intent its features serve [28]; one that names nothing the model holds, under "No business intent" [29]; a group the person named stands under their words (Group and order the work that comes next).
  - Where code repositories are set, its repository stands beside it [30].
  - One that serves two intents stands under the intent of its home [31] [32].
  - Each part is looked up in today's model, in every product of the repository [33].
  - What waits on an issue is its child, and moves up by itself once that has landed [34]; until then it says which and why [35].

  **Who each piece of work waits on**
  - Violet: an agent works on it [36]. A running review shows under its work: who reviews, for how long [17].
  - Yellow: it waits on the person. Work built on another's code that has not landed says so: "Needs #7 on main: it is built on its code" [35]. It is violet while it still builds, coral once it only waits [35], and sky blue with no session yet [37] [6]. An intent is cyan: that is a level and no state [36].
  - A tree that holds something waiting on the person comes first, and the count beside "Now" says how many do [4].

  **Which parts of the model each piece has**
  - Intent, capability and feature there: three green. No feature: F red. The intent alone: C and F red. Nothing: all red [38].
  - When an issue names several features, F is green only when all of them are in the model [39].
  - What an issue serves is taken from the latest record: its plan, then the cause of its fix, then its approvals, then the line in the issue, such as "Serves: garura fn-find-lessons" [40] [41]. With none of these, the issue shows a gap [42].

  **What landed, what was reported and what is left for later**
  - Done lately is green; Later is grey [43].
  - Done lately holds the last 7 issues that were closed as done [81], never from the list [24]. The one that was closed last stands first [82], and each shows its number [76].
  - No pull request stands under Done lately, and no issue that was closed as not planned, because that is not finished work [81].
  - Decided on 2027-01-01, and not built yet: the two rules above. Today Done lately also lists pull requests [87].
  - A report is an open issue in the tracker that is in no other group (A25). The latest 7 show, in grey [43]. Red means that it stops a person's work, and nothing else [16].
  - Until its harm is known, one stays grey (A31).
  - Later holds what the person left for another time (A24) [16]. Its issues show I, C and F, as in Now and Next [44].

  **What is finished and not learned from yet**
  - Decided on 2027-01-01 and 2027-01-02, and not built yet: everything under this heading. Today Drift shows what the product model does not hold [88].
  - Drift means one thing: the work is finished, and /learn-work has not been done on it [74].
  - For Drift an issue is finished when its own folder, with its short-term context, has landed on the base [77]. It stands in Drift while the folder on the base has no mark of /learn-work [78], which that command leaves there when it ends [83].
  - The line goes by itself once that folder holds the mark, also when there was nothing to learn or the person turned the lessons down [83].
  - Drift shows every such issue, with no limit of days or number [84].
  - A project may set a start date for Drift. Then a folder that landed before that date does not count. With no date, every folder counts [79].
  - A person writes that date into the project's settings of Garura, as a day such as 2026-12-24. The day on which a folder first landed decides, because the date is there to keep old folders out [79].
  - An issue that is out of Drift does not come back when more of its work lands later, whether /learn-work has finished on it or its folder is older than the start date. New work gets a new issue [91].
  - A start date that is no day is refused, because Garura never runs on a value it does not know [90]. Until it is right, that message stands under Drift in place of the issues, and the rest of the panel shows as before.
  - An issue with no folder of its own does not show. An issue of which only the product pages have landed shows already [85].
  - The panel asks neither the tracker nor the product model what stands in Drift, and nobody types a line into it [80].
  - So it makes no difference to Drift how an issue was closed. An issue that was closed as not planned stands in Drift too once its folder has landed, though it never stands under Done lately [80] [81].
  - What an issue is about is read from its own folder, because for Drift nothing is looked up in the tracker [89]. When the folder does not say it, the line shows the issue's number and says that the title was not read, as the capability's rules ask.
  - The same issue can stand under Done lately and in Drift: it is finished, and nobody has learned from it yet [76].

  **Opening a piece of work**
  - The keys are those of the executor's panel [49] [50].
  - The phase comes from the issue's folder, so that session need not have a panel open [51].
  - It says in words which parts of the model are there and which are missing [52].
  - When the issue's line and its plan name different features, it shows both [53].
- Acceptance criteria:

  **Opening the panel**
  - Given a list whose first issue was closed as done since, when the panel opens, then that issue stands under Done lately [21] [81]
  - Given a project where the orchestrator was never opened, with a session at work, open issues and an issue closed as done, when the person types /view-orchestrator, then Now, Reported lately and Done lately show them, before anybody is asked anything [24]
  - Given a listed issue that is not where the project's setting says, when the panel shows, then it says so and names the setting [16]
  - Must never: opening the panel starts, checks or lands a piece of work, or writes in an issue [2]
  - Must never: anything is read or opened before the command is typed [54]
  - Must never: another project's session is listed [55]

  **The list and the notes, in the person's own profile**
  - Given the list and notes of the local orchestrator, when this panel opens for the first time, then they are there [56]
  - Given a list left yesterday and no change since, when the panel opens today, then the same work stands in the same order [21]
  - Must never: the list, the notes or a session id is written into the repository [23]
  - Must never: the local panel or command is retired before the person's yes [27]

  **The work of now, under the intent it serves**
  - Given two issues that serve one intent, when they show, then both stand side by side under it [57]
  - Given two products whose intents carry the same number, when an issue of the second shows, then its title is the second's intent [58]
  - Given work that waits for other work, when the other has landed, then it moves up by itself [59]
  - Must never: the panel shows an intent, a capability or a feature that nothing written names [60]
  - Must never: a part that was dropped from the model counts as there [61]

  **Who each piece of work waits on**
  - Given a chain that holds something waiting on the person, when the panel shows, then it comes first and the count says so [62]
  - Given work built on #7, which has not landed, when it shows, then it says so, violet or coral [35]
  - Given a code reviewer at work for 4 minutes on #15, when the panel shows, then "Review: code reviewer, 4 min" stands under #15 [17]
  - Must never: work waiting for other work is coral before its session has started [6]
  - Must never: a piece of work shows as landed while its checks still run [63]

  **Which parts of the model each piece has**
  - Given an issue whose features are all in the model, when it shows, then its I, C and F are green [28]
  - Given an issue that names a capability with no feature, when it shows, then I and C are green, F is red, and the work can go on [64]
  - Given an issue that names two features and the model holds one, when it shows, then F is red [39]
  - Must never: a red letter stops the work [65]
  - Must never: the panel guesses a part nothing written names [42] [60]

  **What landed, what was reported and what is left for later**
  - Given nine issues closed as done that the list never held, when the panel shows, then the 7 that were closed last stand under Done lately in green, the newest first [24] [43] [81]
  - Given nine reported issues, when the panel shows, then the latest 7 stand under Reported lately [43]
  - Given a report the person says to leave for later, when the panel shows, then it stands under Later with its I, C and F [16] [44]
  - Given a report that stops a person's work and has no priority, when the panel shows, then it is red [16]
  - Must never: a pull request, or an issue closed as not planned, stands under Done lately [81]
  - Must never: a report is red because of its priority in the tracker [16]
  - Must never: the panel starts work on a report [2]

  **What is finished and not learned from yet**
  - Given an issue on which nobody has run /learn-work, when its folder lands, then it stands in Drift by itself [77] [78], also when the model holds every feature it names [80]
  - Given an issue in Drift, when its folder on the base gets the mark of a run that had nothing to learn, or whose lessons the person turned down, then its line goes by itself [83]
  - Given a project with a start date for Drift, when an issue's folder landed before that date, then the issue does not stand in Drift [79]
  - Given an issue of which only the product pages have landed, when the panel shows, then it stands in Drift already [85]
  - Given an issue that was closed as not planned, when its folder has landed, then it stands in Drift and not under Done lately [80] [81]
  - Given a start date for Drift that is no day, when the panel opens, then the message that refuses it stands under Drift in place of the issues [90]
  - Given an issue whose folder on the base holds the mark, when more of its work lands later, then it does not stand in Drift again [91]
  - Must never: an issue leaves Drift before /learn-work has ended on it [86]
  - Must never: anyone takes a line out by hand [69]
  - Must never: drift stops other work [70]

  **Opening a piece of work**
  - Given a session with no panel open, when its work is opened, then its phase and count show [51]
  - Given an issue whose line and plan name different features, when it is opened, then both show [53]
  - Given an issue that serves a second intent, when it is opened, then that intent shows [31]
  - Must never: opening a piece of work opens the executor's panel in the session that does the work [71]
  - Must never: the panel answers the question it shows [72]
- Example: Ravi has three clinic sessions. In a fourth he types /view-orchestrator and reads "Now (3), 1 waiting on you"; the eleven pieces of work to come from his local list stand there with his notes. "Patients book without calling" stands in cyan; under it #14 is yellow and asks a question, and #15 is violet, with I and C green and F red, because it names no feature yet. He presses Enter on #14 and reads the whole question on same-day cancelling, that the reminder waits for it, and "Code, 4 of 11". Under Done lately he sees "Reminders are sent once (#22)", under Reported lately "Reminders have stopped (#26)" in red, and under Drift "Reminders are sent once (#22)" again, because nobody has learned from it yet. He types /learn-work #22 in another session; once its mark has landed in the folder of #22, that line is gone.

## Sources
- Checked against: garura a5dd18ddd3cabd29083d9794b8d6137938fabfea
- [1] person: statement-2026-12-28-features-19-to-26.md:9
- [2] person: statement-2026-12-24-panels.md:1
- [3] document: view-executor-definition-and-design.md:420-421
- [4] document: view-executor-definition-and-design.md:422-423
- [5] document: view-executor-definition-and-design.md:370-372
- [6] person: statement-2026-12-24-review.md:1
- [7] document: view-executor-definition-and-design.md:390-418
- [8] document: view-executor-definition-and-design.md:412-417
- [9] document: view-executor-definition-and-design.md:420-422
- [10] document: view-executor-definition-and-design.md:390-400
- [11] document: view-executor-definition-and-design.md:427-433
- [12] document: view-executor-definition-and-design.md:435-436
- [13] document: view-executor-definition-and-design.md:402-405
- [14] document: view-executor-definition-and-design.md:440
- [16] person: interview-2026-12-24.md:1
- [17] person: statement-2026-12-25-who-does-what.md:15
- [18] document: view-executor-definition-and-design.md:443-444
- [19] document: view-executor-definition-and-design.md:443-445
- [20] document: view-executor-definition-and-design.md:533
- [21] document: view-executor-definition-and-design.md:518
- [22] document: view-executor-definition-and-design.md:371
- [23] document: view-executor-definition-and-design.md:533-534
- [24] person: statement-2026-12-24-parts.md:1
- [25] document: view-executor-definition-and-design.md:546-547
- [26] document: view-executor-definition-and-design.md:535
- [27] document: view-executor-definition-and-design.md:556-557
- [28] document: view-executor-definition-and-design.md:570-571
- [29] document: view-executor-definition-and-design.md:457
- [30] person: statement-2026-12-25.md:17
- [31] document: view-executor-definition-and-design.md:484-485
- [32] person: statement-2026-12-24-next.md:6
- [33] document: view-executor-definition-and-design.md:482-483
- [34] document: view-executor-definition-and-design.md:421-422
- [35] person: statement-2026-12-25-who-does-what.md:14
- [36] document: statement-2026-12-24-colours.md:1
- [37] person: statement-2026-12-24-next.md:16
- [38] document: view-executor-definition-and-design.md:452-457
- [39] document: view-executor-definition-and-design.md:459-460
- [40] document: view-executor-definition-and-design.md:477
- [41] document: view-executor-definition-and-design.md:469
- [42] document: view-executor-definition-and-design.md:476
- [43] document: view-executor-definition-and-design.md:440-441
- [44] document: view-executor-definition-and-design.md:436
- [49] document: view-executor-definition-and-design.md:443
- [50] document: view-executor-definition-and-design.md:546
- [51] document: view-executor-definition-and-design.md:444-445
- [52] document: view-executor-definition-and-design.md:437-438
- [53] document: view-executor-definition-and-design.md:477-478
- [54] document: view-executor-definition-and-design.md:567
- [55] document: view-executor-definition-and-design.md:588
- [56] document: view-executor-definition-and-design.md:579
- [57] document: view-executor-definition-and-design.md:576-577
- [58] document: view-executor-definition-and-design.md:581-582
- [59] document: view-executor-definition-and-design.md:568
- [60] document: view-executor-definition-and-design.md:587
- [61] document: view-executor-definition-and-design.md:483
- [62] document: view-executor-definition-and-design.md:569
- [63] document: view-executor-definition-and-design.md:589
- [64] document: view-executor-definition-and-design.md:574
- [65] document: view-executor-definition-and-design.md:459
- [69] document: view-executor-definition-and-design.md:501-502
- [70] document: view-executor-definition-and-design.md:492
- [71] document: view-executor-definition-and-design.md:547
- [72] document: view-executor-definition-and-design.md:590
- [74] person: statement-2027-01-01-2.md:5
- [75] person: statement-2027-01-01-2.md:16
- [76] person: issue-1256.md:9
- [77] person: statement-2027-01-01-2.md:11
- [78] person: statement-2027-01-01-2.md:12
- [79] person: statement-2027-01-01-2.md:21
- [80] person: statement-2027-01-01-2.md:14
- [81] person: statement-2027-01-01-2.md:15
- [82] person: issue-1256.md:28
- [83] person: statement-2027-01-01-2.md:13
- [84] person: issue-1256.md:35
- [85] person: statement-2027-01-01-2.md:17
- [86] person: issue-1256.md:39
- [87] person: issue-1256.md:14
- [88] person: issue-1256.md:18-20
- [89] person: statement-2027-01-01-2.md:7
- [90] code: garura:core/components/commands/_shared/settings.py:12
- [91] person: Q78

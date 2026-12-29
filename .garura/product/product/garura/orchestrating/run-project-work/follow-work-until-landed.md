# Feature: Hand work to sessions and follow it until it lands

Recommended: R84, from the person

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

## Intent
On the person's word a group of issues gets a session of its own, which does the work to its end, has it reviewed by agents who did not make it and lands it on the person's yes, while the person hears first what waits on them [1] [2] [3] [2].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [2]; the executor, the session that has the work, which tests it, has it reviewed and lands it [3].
- Depends on: A14, A17, A33, Q38.
- Read first: bi-49; the capability's rules; Set up a project's work the first time; Group and order the work that comes next; fn-finish-issue-in-every-repository.
- Out of scope: doing the work itself; answering a worker's question for the person [4]; how /review-work decides and how /merge-work merges; choosing the project's merge style; what the panel shows; changing the model; an issue that a command files.

## Expectation
- What the person sees and enters:
  - In the chat, "start #17 and #19"; then the new session, to talk to [2]. Where code repositories are set, "start #17 in web-app"; then a session named "#17 web-app: reset link" [5].
  - In the executor's session, what was tested, who reviewed and what is open; while a review runs, the panels show it [3] [6]. Then that the work is ready; their yes; then that it landed [3].
  - Unasked, or on "where are we?": in the chat, what waits on them and what each holds up, then what is next, then what is done [2] [7].
  - In the chat, an issue and the features proposed for it; their yes, or the right ones [2] [8].
- When it is refused:
  - Hand out a group > a session has it
  - Hand out a group > unread text
  - Hand out a group > unreadable check
  - Have finished work reviewed > a test fails or a finding must be fixed
  - Land ready work > no word and no standing yes
  - Land ready work > it is not ready
  - Land ready work > it is built on code that has not landed
  - Land ready work > the merge is refused
  - Name what an issue serves > no yes
- What the product keeps:
  - In the list: the brief and the group's session [4]; where code repositories are set, which session has the issue and in which repository; without the work that landed [9].
  - For the reviews, only what the commands keep; for what an issue serves, nothing beside the line in the issue.
- What it sends:
  - The brief, to the new session [4].
  - To each reviewer, the change and what it must meet [10].
  - The pull request and its merge [11].
  - One line in the issue, such as "Serves: garura fn-find-lessons" [12].
- Rules:

  **Handing a group to a session**
  - A group, at most 3 issues, has one session, its name starting with their numbers [13].
  - The brief says the issues, what was agreed, the features they serve, where to work, the branch, the files running work changes too [14], which checks count, that the design comes first and waits for a typed yes [4] [2], and to take the work to its end [14].

  **One session for each repository of an issue (R92)**
  - These rules hold where code repositories are set; in a project with home and code in one folder a group goes to a session as above [15].
  - A session has one issue in one repository [15]; issues are not grouped in one session here.
  - The files an issue is to change are compared only with work in the same repository [5].

  **Testing the work and having it reviewed**
  - Before the reviews, the executor brings in the newest base [6] and runs the tests its change touches, or the whole suite when the project's settings ask, also when no Garura command does the work [16].
  - It starts the reviewers in its own session: code, security, test coverage and fresh eyes [6], each fresh, without the executor's reasoning [10].
  - /review-work reviews work with a plan, and a fix without one, which it holds to the defect as reported [17]. It opens the pull request, so it needs the person's word or standing yes [18] [17].
  - The executor puts right what must be fixed [3].

  **Landing ready work**
  - The order is a recommendation: ready work lands while work before it waits [11], unless it is built on that work's unmerged code [19].
  - When the base has moved, the executor brings it in and resolves the conflicts [11]; a fresh reviewer reads those [10].
  - /merge-work lands the work [20]. A standing yes does not skip its page, which only the project's setting turns off; it counts where work lands without /merge-work [21].
  - A group lands as one pull request, with a commit for each issue [22] (Q38). Its issues close (A33).

  **What waits on the person comes first**
  - What waits on the person: a worker's question, a design to approve, ready work that waits for their word [2] [7]. Each is answered in the session that has the work [3].
  - Each names the issue with what it is about, and the work it holds up [2].
  - With nothing waiting on them, it says so first [7].
  - A worker's question is told as the worker asked it, whole [23].

  **Naming in the issue what the work serves**
  - It proposes when it takes an issue in or files one, and only parts the model holds [8] [24].
  - With no feature yet, the line names the capability or the intent the work belongs to [12].
  - Issues without the line are shown once as one list, with one yes for all of it [25].
  - A line that is there is not written again; when the plan names other features, the plan counts [26].
- Acceptance criteria:

  **Handing a group to a session**
  - Given a group in Next, when the person starts it, then a visible session opens with the brief and the group moves to Now [2]
  - Given a group whose files running work changes, when the person starts it, then it opens and they are told which files [14]
  - Given an issue by somebody who does not run the project, when its text changed since the person read it, then the new text shows first and nothing starts [27]
  - Given a line under the project's checks that is no command, when a group is started, then no session starts and the person sees it [27]
  - Must never: a group starts without the person's word [2]
  - Must never: an issue by somebody who does not run the project starts before the person has read its whole text [27]

  **One session for each repository of an issue (R92)**
  - Given #17 needs web-app and api, when the person says to start both, then two sessions open, one named with web-app and one with api [5] [28]
  - Given #17 at work in web-app, when the person starts it in api, then it opens, because that repository has no session for it [28]
  - Given #19 at work in api on a file of the same name, when #17 starts in web-app, then no shared file is reported [5]
  - Must never: two sessions have the same issue in the same repository [28]
  - Must never: a session's name leaves out its repository [5]

  **Testing the work and having it reviewed**
  - Given built work that no reviewer has read, when the person asks, then they are told it is not ready [10]
  - Given a failing test, when the executor runs it, then the work is not ready and the person reads what failed [3]
  - Given reviewed work, when the executor changes it, then a fresh reviewer reads the change before it lands [10]
  - Given settings that ask for the whole suite, when no Garura command does the work, then it still runs before the reviews [16]
  - Must never: an executor reviews its own work [10]
  - Must never: the session that runs the project's work tests or reviews it [3]

  **Landing ready work**
  - Given ready work and no standing yes, when the person has said nothing, then it does not land and they are told it waits [3]
  - Given #17 waiting for an answer and #19 ready, when the person says yes to #19, then #19 lands [11]
  - Given a landed group of #17 and #19, when the merge is done, then both are closed [22]
  - Must never: work lands before its tests and reviews are through [3]
  - Must never: a standing yes for another kind of write lands work [29]

  **What waits on the person comes first**
  - Given a question of #14 that holds up the reminder, when the person asks where things stand, then that question comes first and the reminder is named as held up [2]
  - Given ready work that waits for a word, when the session reports, then it stands before anything that is done [7]
  - Given nothing that waits on the person, when the session reports, then it says so and goes on with what is next [7]
  - Must never: the session answers a worker's question for the person [23]
  - Must never: finished work is told before what waits on the person [7]

  **Naming in the issue what the work serves**
  - Given an issue that names nothing, when the person says yes to the proposed feature, then the issue holds the line and its F shows as the model has it [8]
  - Given the same issue and no answer, when the panel shows, then it shows a gap [8]
  - Given work with no feature in the model, when its capability is agreed, then the line names the capability [12]
  - Must never: a line is written before the person's yes [2]
  - Must never: the line names a part that is not in the model [24]
- Example: Ravi takes in #24, "The day list prints twice"; the session proposes the feature that prints the day list, he says yes, and the issue gains its one line. He says "start the first one", and a session named "17 19 Book a visit" opens; "start #17 in both" would open "#17 web-app: reset link" and "#17 api: reset link". A test fails, and the session fixes it; a reviewer finds a missing message, and once that is fixed and read again the work is ready. He asks "where are we?" and reads "Waits on you: #14, booking online, asks whether a patient may cancel on the same day; the reminder waits for it. Next: #20. Done: #22." He says yes in the session of #17 and #19, and they land while #14 still waits.

## Sources
- [1] person: statement-2026-12-28-features-19-to-26.md:10
- [2] person: statement-2026-12-24-review.md:1
- [3] person: statement-2026-12-25-who-does-what.md:3
- [4] document: view-executor-definition-and-design.md:371, 386, 520-521
- [5] person: statement-2026-12-25.md:17
- [6] person: statement-2026-12-25-who-does-what.md:10-11, 15
- [7] document: view-executor-definition-and-design.md:525
- [8] document: view-executor-definition-and-design.md:475-476
- [9] document: view-executor-definition-and-design.md:524
- [10] person: statement-2026-12-25-who-does-what.md:5
- [11] person: statement-2026-12-25-who-does-what.md:7
- [12] document: view-executor-definition-and-design.md:469
- [13] person: statement-2026-12-24-next.md:6-8, 16
- [14] person: statement-2026-12-25-who-does-what.md:3, 12
- [15] person: statement-2026-12-25.md:8
- [16] person: learned-1216-2026-12-26.md:7
- [17] person: learned-1206-2026-12-26.md:5
- [18] document: view-executor-definition-and-design.md:383-384, 527
- [19] person: statement-2026-12-25-who-does-what.md:14
- [20] document: view-executor-definition-and-design.md:527-529
- [21] person: statement-2026-12-25-who-does-what.md:13
- [22] person: statement-2026-12-24-next.md:7
- [23] document: view-executor-definition-and-design.md:386
- [24] document: view-executor-definition-and-design.md:587
- [25] document: view-executor-definition-and-design.md:487-488
- [26] document: view-executor-definition-and-design.md:477-478
- [27] person: learned-1216-2026-12-26.md:5-6
- [28] person: statement-2026-12-24-code-apart.md:24-25
- [29] document: view-executor-definition-and-design.md:383-384

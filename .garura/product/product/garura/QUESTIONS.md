# Open questions

## Q28 — High priority, low in Next
- Question: An issue has the highest priority in the tracker, but only annoys. Does it stand low in Next, below work that stops a person?
- Feature: fn-group-and-order-next-work
- Proposed answer: Yes. Next goes by what can start, harm and size. The priority in the tracker does not count.
- Rests on: statement-2026-12-24-next.md:10-14, the later decision; Q14, which put priority first
- Why it matters: You decided priority first on 2026-12-17, and another order on 2026-12-24.
- Example: The panel shows "1. Book a visit: stops, small" above "2. Print the day list: annoys, small", though the day list has the highest priority.
- Blocking: no

## Q38 — A commit for each issue after the merge
- Question: A group keeps a commit for each issue, so one can be taken back alone. The merge joins them into one, unless the project's setting keeps them. What happens for a group?
- Feature: fn-follow-work-until-landed
- Proposed answer: The commits are kept. At the first set-up you are asked once to change the project's setting so that merges keep them.
- Rests on: statement-2026-12-24-next.md:7; Merge the work and clean up after it
- Why it matters: Otherwise taking back one issue takes back the whole group.
- Example: #17 and #19 land together; #19 turns out wrong and is taken back, and #17 stays.
- Blocking: no

## Q51 — When a landed copy stays
- Question: An issue needs two repositories and one has landed. Does the copy of the landed one stay until the issue is closed?
- Feature: fn-give-session-own-copy
- Proposed answer: No. It goes at once when its work landed. It stays only when it holds something unsaved, or when this was the last repository and its issue could not be closed yet.
- Rests on: A71, the builder's word on what is built. Against it: statement-2026-12-25.md:12 says that a copy stays while its issue is not closed
- Why it matters: A no clears your machine sooner; a yes changes what the product does today.
- Example: PAY-140 landed in web-app and not in api: web-app's copy goes now.
- Blocking: no

## Q48 — The one list two sessions share
- Question: Two sessions on one issue never write in one file. Does that hold for the shared task list too, where each ticks its own tasks?
- Feature: fn-finish-issue-in-every-repository
- Proposed answer: No, the task list is the one exception. Each session keeps its own working files, and they tick the one list one at a time, each only its own tasks.
- Rests on: A72, the builder's word. Against it: statement-2026-12-25.md:8 names no exception
- Why it matters: A yes changes what the product does today.
- Example: Mia ends task 3 in web-app, Ravi task 2 in api: both ticks land in the one list, one after the other.
- Blocking: no

## Q49 — More work while the landed copy is still there
- Question: The copy of landed work was kept, and more work starts on the same issue. Does it get a new copy beside the kept one?
- Feature: fn-finish-issue-in-every-repository
- Proposed answer: No. It goes on in the kept copy; only when that is gone does it get a new one, from the newest base. Either way it gets its own request, review and yes.
- Rests on: A69, the builder's word. Against it: statement-2026-12-25.md:11 gives later work a new copy
- Why it matters: Work in the kept copy does not start from the newest code.
- Example: PAY-123's copy was kept for a local database. On Friday Mia goes on in that copy.
- Blocking: no

## Q47 — Hidden text inside an agent's own file
- Question: An agent saves the output of a script, and that output shows lines of a test it may not see. It reads its file back. Is that still a leak?
- Feature: fn-keep-agents-to-limits
- Proposed answer: Yes. Its own file is free to read, but hidden text shown from it is still named.
- Rests on: statement-2026-12-25-own-files.md:5
- Why it matters: Otherwise a builder can see the hidden tests through a saved file, and nothing names it.
- Example: A builder saves a test run's output and reads it. The result alone is fine; the test's own lines are a leak.
- Blocking: no

## Q53 — How long the restatement of an interview may be
- Question: After an interview you say yes to a restatement of what you want, of five to eight lines. Does that limit go too?
- Feature: fn-interview-owner
- Proposed answer: No. It stays at five to eight lines.
- Rests on: statement-2026-12-28.md:4, whose list of limits that go does not name it. Against it: statement-2026-12-28.md:2 says a page a person approves has no limit of words
- Why it matters: A yes changes what the product does today.
- Example: A bakery owner reads back six lines: who orders, what they want, why now, and what is left out.
- Blocking: no

## Q56 — The notes of each release, before an upgrade
- Question: You deleted the feature that writes notes with each release of Garura. Does the page before an upgrade still show the notes of each release between the two versions?
- Feature: fn-upgrade-garura
- Proposed answer: Yes. It shows the notes of each release that has some, and says so for a release that has none.
- Rests on: statement-2026-12-28-features-8-to-13.md:11, which keeps "Show what an upgrade changes and wait for a yes" as it was, with its notes, and deletes "Cut each release with notes on what it changes"
- Why it matters: Without notes the person sees only which files change, not what the new version does for them.
- Example: A clinic's project is two releases behind. One release has notes and one has none; the page shows the first and says that the second has none.
- Blocking: no

## Q57 — When the quality bar is checked at light
- Question: At the light depth, when are the checks of the quality bar run: only the checks of types and secrets at each checkpoint, or all of them once, before the run ends?
- Feature: fn-set-depth
- Proposed answer: All of them once, before the run ends, as Garura does today.
- Rests on: what Garura's settings do today. Against it: the page "Set how deep the commands work", which says "basic", the checks of types and secrets at each checkpoint
- Why it matters: Checked once at the end, every rule of the bar is looked at, but a broken rule shows only after all the work is built. With a no, the two basic checks show it earlier, and the other rules are never checked at light.
- Example: A clinic's team builds five tasks at light. A password left in task 1 is found at the end of the run, not at the first checkpoint.
- Blocking: no

## Settled
- Q50 — The verdicts the view shows: Yes, one for each repository, by name, and "none yet" where nobody checked. Decided 2027-01-02
- Q79 — The mark in a project that keeps no evidence: Yes. The mark is left whatever the project keeps as evidence. Decided 2027-01-02
- Q78 — More work on an issue that is out of Drift: The issue does not come back into Drift when more of its work lands later. An issue that is closed does not come back, and new work gets a new issue. Decided 2027-01-02
- Q80 — Who lands the mark after a run on the main branch: The person lands it, together with the lessons. On the main branch /learn-work commits nothing, as today, and the issue leaves Drift once the mark has landed. Decided 2027-01-02
- Q81 — When /learn-work leaves its mark: When the lessons were written, when there was nothing to learn, or when the person turned the lessons down. A complaint of the run's own check, "incomplete", does not hold the mark back. A run that stopped before that leaves no mark. Decided 2027-01-02
- Q42 — Who finds the pages that landed work made untrue: Nobody finds them for the orchestrator panel. Drift names no page of the product model any more, so no session notes such a page in the list. Decided 2027-01-01
- Q75 — Who may type /learn-work: Anyone. The role that was named for it, the tech lead, is the sub-agent that does the work. Decided 2027-01-01
- Q76 — Learning from a range: Yes. A person may name a range of issues, and also a range of pull requests or commits. Then only the commits in that range are read, with the short-term context of the issues they belong to. Decided 2027-01-01
- Q77 — Who must find a lesson meaningful: The person who runs /learn-work, which is the one who typed it. Decided 2027-01-01
- Q74 — Where a practice is kept: With the work intelligence. A standard is what an industry or a domain agrees to do in the same way, as with coding standards and naming standards. Work intelligence is what a developer can do, and it changes with the people and the work on the project. A practice that only one issue showed waits until a second issue shows it too. Decided 2026-12-31. Replaced in one point on 2027-01-01: a practice that one issue showed is learned at once, after the person's yes.
- Q72 — Tests and commit messages as a source of lessons: Yes. The tests count, and they are read, never run. The messages do not count: a commit only says which code landed. Decided 2026-12-30
- Q73 — What a lesson shows: The specific part of the code that this project needs to follow. That part can be a standard, a practice, a design or an architecture. An agent may have written it, but from then on agents need to know that they must follow it. Decided 2026-12-30. Replaced in one point on 2026-12-31: that part is saved with the lesson, and the page to approve does not show it.
- Q69 — Refusing a feature that was there before the change: Only this change. The feature says again what it said before, and your reason is kept. A feature that is new goes as a whole. Decided 2026-12-30
- Q70 — The assumptions a changed feature rests on: Yes. Each assumption that a changed feature rests on stands on the page in full, with the feature that rests on it. Decided 2026-12-30
- Q71 — A yes and an answer in one reply: With your yes to the page that comes again. It marks each line that your answer changed, and one yes confirms everything on it. Decided 2026-12-30
- Q68 — A capability that serves two business intents: Once, under its first intent, with "also serves" and the other intent beside it, as you decided for a feature. When one of its features stands under the other intent, the capability is named there as well, only to show the place. Decided 2026-12-30
- Q65 — A defect that ends with nothing to fix: it asks its question, and there is no analysis to approve. Decided 2026-12-30
- Q63 — A yes in a later run: it holds on the same computer while the analysis is the same; on another computer the person is asked again. Decided 2026-12-30
- Q62 — The last page of a model written from code: it shows what the yes confirms, what changed, the open questions and the links. Decided 2026-12-30
- Q61 — A defect that is understood again after the yes: the new analysis is shown and needs a new yes. Decided 2026-12-30
- Q60 — A lowered quality bar that is put back: a short page and the person's yes come first; it needs no analysis. Decided 2026-12-30
- Q59 — A risky fix in a project that turned the wait off: it waits, as every fix does; no setting turns the wait off. Decided 2026-12-30
- Q58 — One builder for the test and the fix, at light: yes, it still writes both. Decided 2026-12-30
- Q52 — A risky approach with the doubt check off: /fix-work always waits for the yes; /build-work stays as it is. Decided 2026-12-30 (A100)
- Q66 — Several review findings fixed in one go: there is one analysis that covers them all, one page and one yes; each finding still gets its own commit. Decided 2026-12-29 (A94, A95, A96)
- Q64 — The analysis of a new requirement, when it is built: /build-work stays as it is for now; giving its test writer and its builder their part of the analysis is an issue of its own. Decided 2026-12-29
- Q55 — Whether the intent "Decide how much agents do alone, and trust what they did" still says where the work stops for a person: No. Those words left its outcome, because the capability behind them was deleted. Decided 2026-12-28 (A84)
- Q54 — Old intent numbers left on other lines: No, they do not stay: every line that named an old intent names the new one. Decided 2026-12-28
- Q44 — One issue in several repositories: it is planned once and worked by one session for each repository; the first limit to one repository is over. Decided 2026-12-25
- Q45 — More work after a landing: it goes on in a new copy from the newest base, with a request, a review and a yes of its own; while the landed copy is still there: Q49. Decided 2026-12-25
- Q41 — When the check starts: the session that runs the project's work checks nothing; the session that has the work tests it and has it reviewed before it says it is ready. Decided 2026-12-25
- Q30 — A standing yes at the merge's own page: it does not skip the page of /merge-work, which has its own setting; it counts where work lands without /merge-work. Decided 2026-12-25
- Q46 — Two runs that change the same product model at once: It stops at once, says which run is changing the model, and changes nothing; the person starts it again later. Decided 2026-12-24
- Q43 — The issue's number when home and code are one folder: In the branch's name always; in the commits only when the project has no git host at all. Decided 2026-12-24
- Q31 — The next command after the spec: /design-ux after an approved spec; until there is a plan the panel names the command of the next phase, and from then on the one /view-work names. Decided 2026-12-24
- Q32 — A phase the person named: the panel moves on when they type a later command; otherwise it keeps the phase they named. Decided 2026-12-24
- Q35 — A project with no rule of its own for Next: Garura's order is used and the panel says so; a project's page replaces it whole. Decided 2026-12-24
- Q36 — Two groups that change the same file: the one that hurts more goes first, then the smaller, then the older. The other no longer waits for it. Decided 2026-12-24, changed 2026-12-25
- Q39 — How an issue gets into Next: only when the person says so in the chat, Later too; until then it stays under Reported lately. Decided 2026-12-24
- Q40 — Who says how badly an issue hurts and how big it is: the person who reports it; when the issue does not say, the coding agent judges it, and the person can correct it. Decided 2026-12-24
- Q34 — When a reported issue is red: when it stops a person's work, and for no other reason. Decided 2026-12-24
- Q29 — Where a panel looks for an issue: where the project's setting says, through Garura's one tracker client; one that is not there is not found, with the setting to change. Decided 2026-12-24
- Q37 — A session with several issues: the executor panel lists them all, each with its phase and count, and Enter opens one; a single issue opens straight on its phases. Decided 2026-12-24
- Q33 — The model when the /learn-work stop is off: it stays as it is, because it changes only on a person's yes. Decided 2026-12-24. Replaced on 2026-12-30: /learn-work does not update the product model at all.
- Q27 — What the evidence switch keeps when it is off: Yes, as proposed: off keeps nothing, a person's answers, the verdicts and the accepted findings included. Decided 2026-12-21
- Q26 — Which branch carries a local issue's comments: Yes, on the branch of the work it belongs to; the merge checks the work's own last change, so a comment alone never makes it refuse "the head moved". Decided 2026-12-21
- Q25 — Who sees the issues when there is no tracker: the issues and pull requests are committed, or no one else finds them; Garura's README stands, and the code that keeps them out of commits is suspected defect D30. Decided 2026-12-21
- Q24 — An issue's kind where the tracker has no types: Yes, as proposed: the type field where GitHub has types, else a label; on GitLab always a label. Decided 2026-12-21
- Q23 — Which models the settings name: as Garura works today, a model for each step of each role that thinks and one each for the test writer, the builder and the reviewers; nothing reads a "thinking" model; the README is corrected. Decided 2026-12-21
- Q22 — When what the agents opened cannot be checked: the run closes as incomplete, never as done, and says the agents were not checked. Decided 2026-12-21
- Q21 — Which waits a switch turns off: Yes, as proposed: the yes to risky work and an answer from the web or a model are asked whatever the switch says; the README is corrected. Decided 2026-12-18
- Q20 — Whether a lesson may skip the project on its way to Phoenix context: Yes, as proposed: a rule may go to Phoenix context's reviewer straight from the issue; the reviewer's merge is the person's step. Decided 2026-12-17. The part of Garura this was about left the model on 2026-12-28.
- Q18 — What makes a page of context out of date: its source changed after it was written, or an index lists a page that is gone; age alone never. Decided 2026-12-17. The part of Garura this was about left the model on 2026-12-28.
- Q19 — Whether an agent still reads a page that is named: Yes: the agent still reads it, with the warning beside it, and nothing waits; only a person changes the page. Decided 2026-12-17. The part of Garura this was about left the model on 2026-12-28.
- Q17 — What the purge of an uninstall may take away: As Garura does today: only the coding tool's settings outside the project that the record names, never the team's work or any context; the tool's words are put right. Decided 2026-12-17
- Q15 — Whether the install may bring Phoenix context on the machine up to date: Yes, as Garura does today: the install brings that copy up to date, and the admin tool's words are put right. Decided 2026-12-17
- Q16 — Where a person gets the prompt that installs or upgrades Garura: One prompt for both, shown where the one line is shown today; it names the version, and the agents treat it as an upgrade when the project already has Garura's settings. Decided 2026-12-17
- Q14 — What Garura's choice of the next piece of work rests on: the issue's priority first, then who reported it, or any other field that says how important the issue is; not the plan alone. Decided 2026-12-17
- Q13 — The list of all open work when the tracker is down: Yes, as Garura does today: every issue with a branch or a plan is listed, with the note. Decided 2026-12-17
- Q11 — A sign-off when QA never ran: Yes, as Garura does today: it is recorded only when the person says they sign off despite having no verdict, and the comment says QA has not run on this work. Decided 2026-12-17
- Q12 — Whether a changelog line must be a rule: No, as Garura does today: a changelog line is one line a user of the product understands; only lessons for the project's context and decision records are rules. Decided 2026-12-17
- Q10 — The project's own tests when the person names other lenses: No, as Garura does today: only the lenses the person names run, and the project's own tests run when the functional lens is in the run. Decided 2026-12-17
- Q9 — Whether a project may turn off the yes before a merge: Yes, as proposed: the yes is asked unless the project turns it off; with it off the work lands with no yes, and a file nobody can place is left out, never committed. Decided 2026-12-17
- Q8 — How often a fix goes back to be understood again: twice at most; after the second time, the run stops and shows the person what was tried. Decided 2026-12-17
- Q6 — The decision records when the design needs no approval: yes, every record still waits for a person's yes; when the design needs no approval, the last page asks only about the records waiting. Decided 2026-12-17
- Q7 — Whether a build stops for the person: it never builds all open tasks; it builds the tasks /shape-work made for the current branch's issue, one at a time, committing each, with no stop after each task. Decided 2026-12-17
- Q5 — A missing architecture choice: nothing stops; the design is made from what the context tool gives back, and needs the person's approval only when it rests on Phoenix context or beyond. Decided 2026-12-16
- Q3 — How a settled question of the screens reads: Yes, as already decided for Q1: a settled question keeps only its topic, what the product does and the date. This is the approach for every capability. Decided 2026-12-16
- Q4 — Where the screens are kept: The code is right: the screens sit in the product's own folder of screens, one for each product. The README, the commands and the skills follow the code. Decided 2026-12-16
- Q1 — How a settled question reads: Keep only the topic, the date and what the product does; the whole question is not stored. Decided 2026-12-16
- Q2 — Behaviours only the code holds: features, kept as they behave; a feature only a document lists is suggested; one a document lists that the code or its history shows was dropped is suggested and tracked. Decided 2026-12-16

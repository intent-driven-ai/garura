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

## Q42 — Who finds the pages that landed work made untrue
- Question: Who finds the pages that landed work made untrue: the session that did the work, or the one that runs the project?
- Feature: fn-show-project-work
- Proposed answer: The session that did the work names them, and the other notes them in its list.
- Rests on: statement-2026-12-25-who-does-what.md:3; before, statement-2026-12-24-review.md:1 gave it to the session with the panel
- Why it matters: If each leaves it to the other, a page stays wrong and Drift does not show it.
- Example: #22 landed. Its session names the page that still says two reminders are sent, and Drift shows it.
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

## Q50 — The verdicts the view shows
- Question: An issue is in several repositories. Does /view-work show the QA verdict of each?
- Feature: fn-show-issue-state
- Proposed answer: Yes, one for each repository, by name, and "none yet" where nobody checked.
- Rests on: statement-2026-12-25.md:13, each repository gets its own verdict. Today the view shows one, of the repository it looks at
- Why it matters: One pass could hide the fail of another repository.
- Example: PAY-140 shows "web-app: pass" and "api: fail".
- Blocking: no

## Q47 — Hidden text inside an agent's own file
- Question: An agent saves the output of a script, and that output shows lines of a test it may not see. It reads its file back. Is that still a leak?
- Feature: fn-keep-agents-to-limits
- Proposed answer: Yes. Its own file is free to read, but hidden text shown from it is still named.
- Rests on: statement-2026-12-25-own-files.md:5
- Why it matters: Otherwise a builder can see the hidden tests through a saved file, and nothing names it.
- Example: A builder saves a test run's output and reads it. The result alone is fine; the test's own lines are a leak.
- Blocking: no

## Q52 — A risky approach with the doubt check off
- Question: With the doubt check off, who still asks for your yes to a risky approach?
- Feature: fn-get-yes-before-risky-work
- Proposed answer: /build-work always asks, saying that nobody doubted the approach. /fix-work shows the analysis and waits for your yes, as for every fix; only a project that turned that wait off sees the analysis and is not asked. This differs from Q21, which says no switch turns this yes off.
- Rests on: statement-2026-12-29.md:19, by which every fix waits by default and a project that says off is shown the analysis; statement-2026-12-25-approved-risk.md:18, 21, which add no other stop
- Why it matters: In a project that turned both off, a risky fix starts with nobody asked.
- Example: With the check and the wait both off, a fix that deletes double refunds shows its analysis and goes on; a task that deletes old visits still waits for a yes.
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

## Q58 — One builder for the tests and the fix, at light
- Question: You decided that the builder does not see the tests that will be written. At the light depth one builder writes both the test and the fix. Does that stay?
- Feature: fn-analyse-change
- Proposed answer: Yes. At light the one builder still writes both, the test first, so it gets both parts of the analysis; at standard and deep the two stay apart.
- Rests on: the rule of the capability "Fix a reported defect, or a review finding, with a test that fails first", which says that at light one builder writes both. Against it: statement-2026-12-29.md:22 names no exception
- Why it matters: A no means that light needs a second agent for every fix, which takes longer and costs more.
- Example: At light one builder writes the test that a code counts once, sees it fail, and makes the fix; at standard one writes the test and another makes the fix.
- Blocking: no

## Q59 — A risky fix in a project that turned the wait off
- Question: A project has turned the wait of /fix-work off, and a fix touches something risky, such as money or sign-in. Does it still wait for your yes?
- Feature: fn-approve-analysis
- Proposed answer: Yes, as today: when the approach of a risky fix is doubted by fresh reviewers, it waits for your yes whatever that setting says. Every other fix shows its analysis and goes on.
- Rests on: Q21, which says that no switch turns off the yes to risky work; statement-2026-12-29.md:19, which says that such a project keeps what it has. A risky fix that nobody doubts is Q52
- Why it matters: A no lets a fix that moves money or deletes records start with nobody asked.
- Example: A shop turned the wait off. A wrong label on a button is fixed at once; a refund that is paid twice waits for a yes.
- Blocking: no

## Q60 — A lowered quality bar that is put back
- Question: A review finds that the quality bar was lowered, and /fix-work puts it back as it was. No agent works on that. Does it need an analysis in seven parts too?
- Feature: fn-fix-review-finding
- Proposed answer: No. It keeps the page it has today, which says what will be put back, and by default it waits for your yes like every other fix. That is for a lowered bar fixed alone; fixed together with other findings, it stands in the one analysis of them all, as you decided (Q66).
- Rests on: the feature "Fix a review finding", which puts the bar back with no agent and shows one page first. Against it: statement-2026-12-29.md:19 speaks of every fix
- Why it matters: A yes to seven parts means that an agent has to analyse something a script only puts back.
- Example: A change lowered the coverage limit from 90 to 70. The page says that it goes back to 90, and you say yes.
- Blocking: no

## Q61 — A defect that is understood again after your yes
- Question: You approved on 2026-12-17 that a defect is understood again, up to twice, before the run stops to ask you (R17, not built yet). Now a changed analysis needs a new yes. Once R17 is built, which of the two holds?
- Feature: fn-find-defect-cause
- Proposed answer: The new yes. Each time the defect is understood in another way, you read what changed and say yes before the fix goes on.
- Rests on: statement-2026-12-29.md:18, the later decision, which names no exception. Against it: Q8, which stops the run only after the second new understanding
- Why it matters: A yes means that a fix can wait for you up to twice more; a no means that it goes on with a cause you never read.
- Example: You approved a fix in the total of the basket. After three tries the cause turns out to be in the list of codes; you are shown that and asked again.
- Blocking: no

## Q62 — The last page of a model written from code
- Question: You decided that the last page of a model written from code no longer takes the README's summary or the list of assumptions. What do you read there instead?
- Feature: fn-confirm-model
- Proposed answer: What your yes confirms, each part by name; what changed since last time; the open questions; and the links. It has no analysis in seven parts, because the model describes what is there and nothing is going to be built.
- Rests on: statement-2026-12-29.md:21, which changes nothing else of such a model; statement-2026-12-29.md:15, which names what stands on the page beside the parts of the analysis
- Why it matters: Without an answer the page could be nearly empty, or an analysis would be written for a change that does not exist.
- Example: The model of a clinic's booking app is written from its code. The last page names its four capabilities and its two open questions, and asks for your yes.
- Blocking: no

## Q63 — A yes to an analysis, in a later run or on another computer
- Question: You said yes to an analysis, and the work goes on in a later run, perhaps on another computer. Does your yes still hold?
- Feature: fn-approve-analysis
- Proposed answer: Yes, in both, while the analysis is word for word what you approved. The approach to risky work keeps its own rule: on another computer you are asked once more.
- Rests on: statement-2026-12-29.md:18, which ends a yes only when the analysis changes. Against it: statement-2026-12-25-approved-risk.md:19, by which a yes to a risky approach counts only on the computer where it was given
- Why it matters: A no for another computer means that you are asked twice about the same words when a colleague takes the work over.
- Example: You approve the fix of a wrong total in the evening. A colleague goes on with it the next morning, and the fix starts without asking again.
- Blocking: no

## Q65 — A defect that ends with nothing to fix
- Question: Sometimes a defect cannot be made to happen, turns out to be something new, or needs a decision from you first. Does that also need the seven parts and your approval?
- Feature: fn-find-defect-cause
- Proposed answer: No. The run stops, says what it tried or read, and asks its question, as today. The seven parts and the page come when there is something to fix.
- Rests on: statement-2026-12-29.md:19, which speaks of every fix. Against it: statement-2026-12-29.md:10 and statement-2026-12-29-where-it-came-from.md:6, by which an analysis always has all its parts, seven of them
- Why it matters: A yes means that you are asked to approve an analysis whose approach and tests are empty.
- Example: A visit shows on the wrong day on one phone only, and nobody can make it happen again. You are asked which phone it was, and approve nothing.
- Blocking: no

## Settled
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
- Q33 — The model when the /learn-work stop is off: it stays as it is, because it changes only on a person's yes. Decided 2026-12-24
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

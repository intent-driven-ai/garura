# Open questions

## Q28 — High priority, low in Next
- Question: An issue has the highest priority in the tracker, but only annoys. Does it stand low in Next, below work that stops a person?
- Feature: fn-order-groups-of-work
- Proposed answer: Yes. Next goes by what can start, harm and size. The priority in the tracker does not count.
- Rests on: statement-2026-12-24-next.md:10-14, the later decision; Q14, which put priority first
- Why it matters: You decided priority first on 2026-12-17, and another order on 2026-12-24.
- Example: The panel shows "1. Book a visit: stops, small" above "2. Print the day list: annoys, small", though the day list has the highest priority.
- Blocking: no

## Q38 — A commit for each issue after the merge
- Question: A group keeps a commit for each issue, so one can be taken back alone. The merge joins them into one, unless the project's setting keeps them. What happens for a group?
- Feature: fn-land-checked-work
- Proposed answer: The commits are kept. At the first set-up you are asked once to change the project's setting so that merges keep them.
- Rests on: statement-2026-12-24-next.md:7; Set how finished work lands on its base
- Why it matters: Otherwise taking back one issue takes back the whole group.
- Example: #17 and #19 land together; #19 turns out wrong and is taken back, and #17 stays.
- Blocking: no

## Q42 — Who finds the pages that landed work made untrue
- Question: Who finds the pages that landed work made untrue: the session that did the work, or the one that runs the project?
- Feature: fn-hold-drift-until-model-catches-up
- Proposed answer: The session that did the work names them, and the other notes them in its list.
- Rests on: statement-2026-12-25-who-does-what.md:3; before, statement-2026-12-24-review.md:1 gave it to the session with the panel
- Why it matters: If each leaves it to the other, a page stays wrong and Drift does not show it.
- Example: #22 landed. Its session names the page that still says two reminders are sent, and Drift shows it.
- Blocking: no

## Q44 — One issue in several repositories, at first
- Question: You decided on one executor for each repository of an issue. May the first version refuse a second repository while the first has not landed?
- Feature: fn-give-executor-own-copy
- Proposed answer: One executor for each repository stays the rule. Refusing the second is only a step of the build, until a plan can split the work.
- Rests on: statement-2026-12-24-code-apart.md:24; design-2026-12-24-code-apart.md:95, which builds it later; statement-2026-12-25-what-the-reviews-settled.md:18-20, which refuses it at first; clarifications-2026-12-25.md:13-14
- Why it matters: Otherwise a first limit becomes the rule.
- Example: At first, PAY-140 is refused in api: "PAY-140 is at work in web-app, and one issue in several repositories is not built yet. File an issue of its own for api."
- Blocking: no

## Q45 — More work after a landing
- Question: An issue landed, its branch was deleted, and more work is needed. Does the run stop, or start a new branch from the base?
- Feature: fn-give-executor-own-copy
- Proposed answer: It starts a new branch from the base and says so. It stops only when the lost branch held unlanded work.
- Rests on: design-2026-12-24-code-apart.md:44, a commit after a landing opens the repository again; clarifications-2026-12-25.md:5-6
- Why it matters: Otherwise no landed issue can be opened again.
- Example: PAY-123 landed on Monday. On Friday the reset link fails again, and /fix-work PAY-123 starts a new branch.
- Blocking: no

## Q47 — Hidden text inside an agent's own file
- Question: An agent saves the output of a script, and that output shows lines of a test it may not see. It reads its file back. Is that still a leak?
- Feature: fn-find-agent-leaks
- Proposed answer: Yes. Its own file is free to read, but hidden text shown from it is still named.
- Rests on: statement-2026-12-25-own-files.md:5
- Why it matters: Otherwise a builder can see the hidden tests through a saved file, and nothing names it.
- Example: A builder saves a test run's output and reads it. The result alone is fine; the test's own lines are a leak.
- Blocking: no

## Settled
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
- Q20 — Whether a lesson may skip the project on its way to Phoenix context: Yes, as proposed: a rule may go to Phoenix context's reviewer straight from the issue; the reviewer's merge is the person's step. Decided 2026-12-17
- Q18 — What makes a page of context out of date: its source changed after it was written, or an index lists a page that is gone; age alone never. Decided 2026-12-17
- Q19 — Whether an agent still reads a page that is named: Yes: the agent still reads it, with the warning beside it, and nothing waits; only a person changes the page. Decided 2026-12-17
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

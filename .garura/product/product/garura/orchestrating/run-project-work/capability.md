# Capability: Run a project's work across its sessions, on the person's word

Serves: bi-49

The session in which a person typed /view-orchestrator sets the project's work up and hands it to sessions of its own [1]. Each, the executor of its work, does it to its end: tests, reviews, fixes, pull request, merge and what follows [4].

**Built and confirmed** (R84) [7].
**For:** the person who runs a project in several sessions (A14).
**Out:** showing the work or one session's tasks (the panels); the agents of a whole team (Argus) [2].
**Never:** acts without the person's word or their standing yes [1]; builds, tests, reviews or merges in the session that orchestrates; lets an executor review its own work [4]; answers a worker's question for the person; opens another project's work [3].

## Rules

- The person starts, merges and puts issues in Next by what they say in the chat [1].
- The order is a recommendation: only work built on another's code that has not landed waits [5].
- It writes outside this machine (an issue, a push, a merge) only when the person asked, or the notes quote their standing yes for that kind of write [3].
- The way of working comes with Garura, for any project from the first day; the notes hold only what is particular to it [1].
- No Garura command changes for this; each still asks its own questions [1].
- An issue by somebody who does not run the project starts only after the person has read its whole text; changed since, the new text is shown first [6].
- The list and the notes are the panel's, kept outside the repository [2].
- What could not be read is named, never guessed (A18).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Set up a project's work|person|/view-orchestrator for the first time there; then their yes|a proposed order; the issues they agreed to, in Next|no session is at work and no issue is open: "No work yet in this project. Give an issue number, or say what you want done."|
|Ask what is particular to the project|product|the project's own pages, the person's answers|the checks and the standing yeses, in the notes|none|
|Hand out a group|person|the group, or an issue in one repository|a new session, with its brief; the files running work changes too|a session has it: "#<n> is already at work in the session <name>."; unread text: "Read #<n> first, its writer does not run this project: <its text>"; unreadable check: "No session started. This line under the checks in the notes is no command: <the line>"|
|Have finished work reviewed|product|the change, what was agreed, the project's checks|what the tests and the reviewers found|a test fails or a finding must be fixed: "#<n> is not ready to land: <what is open>."|
|Land ready work|person|their word in the executor's session, or a standing yes|the work on its base, its issues closed and out of Next|no word and no standing yes: "#<n> is ready and waits for your word to land."; it is not ready: "#<n> cannot land yet: <what is open>."; it is built on code that has not landed: "Needs #<m> on main: it is built on its code."; the merge is refused: no message, because /merge-work says why itself|
|Tell what waits|product|the list, the sessions|what waits on the person, then next, then done|none|
|Name what an issue serves|person|their yes to the proposed features|the line in the issue|no yes: "Nothing was written in #<n>. The panel shows a gap until you say yes."|

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:533-534, 549
- [3] document: view-executor-definition-and-design.md:381-386
- [4] person: statement-2026-12-25-who-does-what.md:3, 5
- [5] person: statement-2026-12-25-who-does-what.md:7, 14
- [6] person: learned-1216-2026-12-26.md:5-6
- [7] person: statement-2026-12-28-confirmed.md:3-13

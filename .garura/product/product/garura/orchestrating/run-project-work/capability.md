# Capability: Run a project's work across its sessions, on the person's word

Serves: bi-36

The session in which a person typed /view-orchestrator sets the project's work up, hands it to sessions of its own, checks what comes back and lands it [1].

**Built, not confirmed yet** (R84).
**For:** the person who runs a project in several sessions (A14).
**Out:** showing the work (the orchestrator panel); the tasks inside one session (the executor panel); the agents of a whole team (Argus) [2].
**Never:** acts without the person's word or their standing yes [1]; builds anything itself; calls work done on a worker's word; answers a worker's question for the person [3]; opens another project's work [4].

## Rules

- Nothing happens by itself. The person starts, checks and merges by what they say in the chat [1].
- It writes outside this machine (an issue, a push, a merge) only when the person asked for it, or when the notes quote their standing yes for that kind of write [5].
- The way of working comes with Garura and holds from the first day in any project; the notes hold only what is particular to the project [1].
- No Garura command changes for this [1]. Each command still asks its own questions, and the person answers them.
- An issue enters Next only on the person's word [1].
- The list and the notes are the ones the panel shows, kept outside the repository [6].
- What could not be read is said to be not read, never guessed (A18).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Set up a project's work|person|/view-orchestrator for the first time there; then their yes|a proposed order; the issues they agreed to, in Next|no session is at work and no issue is open: "No work yet in this project. Give an issue number, or say what you want done."|
|Ask what is particular to the project|product|the project's own pages, the person's answers|the checks and the standing yeses, in the notes|none|
|Hand out a group|person|the group, in the chat|a new session, with its brief|it changes the same files as running work: "#<n> changes the same files as #<m>, which is running. It can start when #<m> has landed."; a session has it: "#<n> is already at work in the session <name>."|
|Check finished work|product|the change, the brief, the project's checks|the work, checked|a check fails: "#<n> is not ready to land: <what failed>."|
|Land checked work|person|their word in the chat, or a standing yes|the work on its base, its issues closed and out of Next|no word and no standing yes: "#<n> is checked and waits for your word to land."; it is not checked: "#<n> has not passed its check: <what is open>."; the merge is refused: no message, because /merge-work says why itself|
|Tell what waits|product|the list, the sessions|what waits on the person, then next, then done|none|
|Name what an issue serves|person|their yes to the proposed features|the line in the issue|no yes: "Nothing was written in #<n>. The panel shows a gap until you say yes."|

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:549
- [3] document: view-executor-definition-and-design.md:382, 385-386
- [4] document: view-executor-definition-and-design.md:381
- [5] document: view-executor-definition-and-design.md:383-384
- [6] document: view-executor-definition-and-design.md:533-534

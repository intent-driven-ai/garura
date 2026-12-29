# Capability: See a project's work across its sessions, in the orchestrator panel

Serves: bi-49

A person types /view-orchestrator, and a side panel shows what runs now, what waits on them, what comes next, what landed and where the model is behind [1] [2].

**Built and confirmed** (R81, R83) [24].
**For:** whoever runs a project in several sessions (A14).
**Out:** running the work (C25) [22]; the phases and tasks of one session (the executor panel) [3]; the agents of a whole team (Argus) [4].
**Never:** starts, hands out, checks or lands work, or writes in an issue [1]; stands blank [22]; lists another project's sessions [6]; answers a question for the person [6]; shows a part of the model that nothing written names [6].

## Rules

- Nothing opens or is read before the command [10].
- The panel writes only its own list and notes [1].
- Work to come shows in groups of at most 3 issues with one intent and one capability [19], ordered by the project's rule [20].
- Now comes from the project's other sessions at work, Reported lately from the tracker, Done lately from the tracker's closed issues, merged work and finished sessions. They fill by themselves, with no list or set-up [23].
- Only Next and Later start empty [23]. An issue enters them only on the person's word; until then it stays under Reported lately [21].
- An issue's harm and size come from its reporter, else the session with the panel judges them; the person's correction in the chat is kept [21].
- Issues are found only through Garura's one tracker client, by the project's setting [21].
- A gap in the product model never stops the work [13] or decides its order; it shows as drift [18].
- Sessions are read every 2 seconds, the tracker every minute [14].
- The install lays it as the executor's (A23), with its colours and keys [15].
- What could not be read shows as not read (A18).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Open the orchestrator panel|person|nothing|the panel, with Next, Later and the notes as they were left|the session does a piece of work: "This session does a piece of work. Type /view-orchestrator in another session."|
|Show the project's work|product|sessions, tracker, merged work, list, model|the panel|an issue is not found: "#<n> was not found in <where this project keeps its issues>. To look elsewhere, change tracker.platform in Garura's settings."|
|Show the work to come|product|the listed issues, the model, the running work, the rule|the groups in order, each with why|none|
|Order the work by the project's rule|product|the project's page|the rule used|the project has no such page: "No project rule for Next. Garura's is used."; the page cannot be understood: "Project rule for Next not understood. Garura's is used."|
|Put an issue in the list|person|the issue, in the chat|the issue, in Next or Later|none|
|Correct how badly an issue hurts, or its size|person|the issue and the word, in the chat|the issue with that word|none|
|Pin a group|person|the group, in the chat|the group at the top of Next|none|
|Name a group|person|issues and words, in the chat|the group, whole|none|
|Show the drift|product|what landed, the pages noted, the model|a line for each piece the model lacks [17]|none|
|Open a piece of work|person|a line of the panel|all of that work|none|

## Sources
- [1] person: statement-2026-12-24-panels.md:1
- [2] document: view-executor-definition-and-design.md:371-372
- [3] document: view-executor-definition-and-design.md:541-542
- [4] document: view-executor-definition-and-design.md:549
- [6] document: view-executor-definition-and-design.md:587-590
- [10] document: view-executor-definition-and-design.md:379
- [13] document: view-executor-definition-and-design.md:459
- [14] document: view-executor-definition-and-design.md:441
- [15] document: view-executor-definition-and-design.md:443, 546
- [17] document: view-executor-definition-and-design.md:495-499
- [18] person: statement-2026-12-24-next.md:14
- [19] person: statement-2026-12-24-next.md:5-8
- [20] person: statement-2026-12-24-next.md:18
- [21] person: interview-2026-12-24.md:1
- [22] person: statement-2026-12-24-review.md:1
- [23] person: statement-2026-12-24-parts.md:1
- [24] person: statement-2026-12-28-confirmed.md:3-13

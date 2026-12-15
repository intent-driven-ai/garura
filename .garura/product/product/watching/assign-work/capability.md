# Capability: assign work to developers' agents

**For:** the orchestrator assigns tracker issues to developers, and each developer's Argus agent takes their work (statement-2026-12-15-c.md:1).
**Serves:** bi-4

## In / Out / Never
- In: assigning the tracker's issues, and the Argus agents that take them.
- Out: changing an issue in the tracker (A17); acting on a job Garura runs (issue-1085.md:30); Argus hosted for many users (statement-2026-12-15.md:1); starting assigned work on its own (statement-2026-12-15-d.md:1).
- Never: Argus sends to the machine Garura runs on; the agent asks (statement-2026-12-15.md:8).

## Rules
1. Each developer who runs Garura has an Argus agent with its own ID, which asks in the background to register (statement-2026-12-15-d.md:2, statement-2026-12-15-e.md:1). Setting it up is not Garura's job; it is installed beside Garura (statement-2026-12-15-g.md:3-4, statement-2026-12-15-h.md:3). Argus accepts an agent an admin pre-approved and gives its claims; any other waits with a handshake until approved: by an admin, for now by Argus itself (statement-2026-12-15-e.md:1, statement-2026-12-15-f.md:4-5, 11).
2. Each task an agent can do needs a claim; the claims now are: read the event queue, send the status of its current jobs, use the Argus tool (statement-2026-12-15-f.md:3). The agent has a queue of its own, and sends events while it goes on reading (statement-2026-12-15-g.md:16). Work goes only to an agent with the claim to read the event queue, and only its own developer's (statement-2026-12-15-c.md:1, A15).
3. The issues shown are those of the connected tracker (A18); one issue goes to one developer at a time (A19).
4. Each assignment is taken once, then held as taken (statement-2026-12-15.md:8).
5. The refusal messages below are proposed wording (A5).
6. Taken work waits in the developer's queue until they ask for the next work (statement-2026-12-15-d.md:1, A20). Its developer may ask the Argus agent for the events it keeps (statement-2026-12-15-d.md:2).

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Assign an issue | orchestrator | the issue, the developer | the Assignment | the issue is assigned already: "This issue is already assigned."; the developer has no Argus agent: "This developer has no Argus agent yet."; the tracker cannot be reached: "The tracker cannot be reached. Try again soon." |
| Pre-approve an agent | admin | the developer's name | the pre-approved Argus agent, its ID and the install prompt, from Argus (statement-2026-12-15-g.md:15) | no developer name is given: "Give the developer's name." |
| Register an agent | an Argus agent | its ID | its claims, or access to its registration event queue | Argus cannot be reached: no message, because the agent asks again later (A14) |
| Approve an agent | Argus, for now | the waiting Argus agent | the agent, approved | the agent no longer waits: no message, because no person acts there |
| Take assigned work | an Argus agent | its claims | its developer's Assignments not taken yet | the agent lacks the claim to read the event queue: no message, because the agent gets nothing; nothing is assigned: no message, because the list is empty |

## Sources
- statement-2026-12-15-g.md:3-5, 15-16
- statement-2026-12-15-f.md:3-11
- statement-2026-12-15-e.md:1
- statement-2026-12-15-c.md:1
- statement-2026-12-15-d.md:1-2
- statement-2026-12-15.md:1, 8
- issue-1085.md:30

# Capability: see the agents at work

**For:** the orchestrator sees, like a control centre, how the agents of each developer she assigned work to go about it: how many work, on which issues, with which models and how many tokens (statement-2026-12-15-b.md:1), and the jobs planned next (statement-2026-12-15.md:7).
**Serves:** bi-3

## In / Out / Never
- In: the jobs each developer's Argus agent reports, their states, and showing them to the orchestrator.
- Out: assigning work, which is cap-assign-work (statement-2026-12-15-c.md:1); starting, stopping or changing a job; Argus shows and never acts on a job (issue-1085.md:30). Argus as a service hosted for many users, which is later (statement-2026-12-15.md:1).
- Never: Argus sends anything to the machine Garura runs on (statement-2026-12-15.md:8).

## Rules
1. The developer's Argus agent sends an update to Argus each time a job is planned or changes state, with its developer, issue, model and tokens used so far; Argus shows the update. Sending job events is the agent's job, not Garura's (statement-2026-12-15.md:7-8, statement-2026-12-15-b.md:1, statement-2026-12-15-g.md:13, A15).
2. A job's states are the states Garura tracks, named as Garura names them; Argus adds none and renames none (statement-2026-12-15-b.md:1).
3. Jobs are shown by developer: for each, how many agents are working, then each job with its project, issue, command, agent, model, tokens and state (statement-2026-12-15-b.md:1, issue-1087.md:14).
4. Garura's work never waits on Argus: a job goes on when Argus cannot be reached (A14). The agent sends and reads at the same time, so sending never holds up reading (statement-2026-12-15-g.md:16).
5. The refusal messages below are proposed wording (A5).
6. Argus keeps a job's update only when the developer's Argus agent holds the claim to send the status of its current jobs (statement-2026-12-15-f.md:3).

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Report an agent's job | an Argus agent | the developer, the issue, the agent, its job, its model, the tokens used so far and the job's state | the Agent job, kept by Argus with that state | Argus cannot be reached: no message, because Garura's work goes on without it; the state is not one Garura tracks: no message, because Argus keeps the last state it was sent; the developer's Argus agent does not hold the claim to send the status of its current jobs: no message, because Garura's work goes on without it |
| See the agents at work | orchestrator | nothing | each developer with how many agents work, and each Agent job | nothing runs and nothing is planned: "No agent is working, and nothing is planned." |

## Sources
- statement-2026-12-15-g.md:13, 16
- statement-2026-12-15-f.md:3
- statement-2026-12-15.md:1, 7-10
- statement-2026-12-15-b.md:1
- issue-1085.md:30
- issue-1087.md:14

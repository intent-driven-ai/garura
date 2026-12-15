# Feature: Report each agent's job to Argus

Serves: bi-3   ·   Stage: confirmed - 2026-12-15

## Intent
Each time a job of a developer's agents is planned or changes, their Argus agent tells Argus, and the work never waits for Argus.

## Context
- Who: the developer's Argus agent, not Garura (statement-2026-12-15-g.md:13); no person acts here.
- Depends on: A14, A15
- Read first: rules 1, 2 and 4 of cap-agent-work
- Out of scope: what the orchestrator sees (fn-see-agents-at-work); whether an Argus agent may run without Garura, left to the technical design (statement-2026-12-15-h.md:3).

## Expectation
- What the person sees and enters: nothing here.
- When it is refused:
  - Report an agent's job > Argus cannot be reached
  - Report an agent's job > the state is not one Garura tracks
  - Report an agent's job > the developer's Argus agent does not hold the claim to send the status of its current jobs
- What the product keeps: an Agent job, with its developer, project, issue, command, agent, job, model, tokens used so far, state and when it changed.
- What it sends: each change of a job to Argus (statement-2026-12-15.md:8, 10).
- Rules: rules 1, 2 and 6 of cap-agent-work.
- Acceptance criteria:
  - Given a command plans a job, when the Argus agent reports it, then Argus holds it in Garura's planned state, with the facts DATA.md names.
  - Given a planned job starts, when the Argus agent reports it, then Argus holds it in Garura's running state, with the time it started.
  - Given a running job has used more tokens, when the Argus agent reports it, then Argus holds the new token count.
  - Given Argus cannot be reached, when an agent starts its job, then the job runs as it would without Argus.
  - Must never: an agent waits for Argus before it starts or ends its job.
  - Must never: a job reported for one developer is held under another.
- Example: A developer's build command plans tasks 3 and 4 of a shop's checkout issue; their Argus agent reports both as planned, then task 3 as running at 10:02, then its token count at 10:20.

## Sources
- statement-2026-12-15-g.md:13, 16
- statement-2026-12-15-f.md:3
- statement-2026-12-15.md:7-10
- statement-2026-12-15-b.md:1

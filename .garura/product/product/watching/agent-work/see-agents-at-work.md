# Feature: See each developer's agents at work

Serves: bi-3   ·   Stage: confirmed - 2026-12-15

## Intent
The orchestrator sees each developer's agents at work as Garura last reported them, and Argus never acts on them.

## Context
- Who: the orchestrator, who assigns work to developers' agents (statement-2026-12-15-b.md:1, statement-2026-12-15-c.md:1), known by the name set where Argus runs (A1).
- Depends on: A1, A5, A15
- Read first: bi-3; rules of cap-agent-work
- Out of scope: assigning work (fn-assign-an-issue); starting, stopping or changing a job; a history of past jobs.

## Expectation
- What the person sees and enters: each developer by name, with how many of their agents are working; under each, every job with its project, issue, command, agent, model, tokens used so far, state as Garura names it, and since when (statement-2026-12-15-b.md:1). She enters nothing. A new update shows without her asking (statement-2026-12-15.md:8).
- When it is refused:
  - See the agents at work > nothing runs and nothing is planned
- What the product keeps: nothing new; it shows each Agent job.
- What it sends: nothing.
- Rules: rules 2 and 3 of cap-agent-work.
- Acceptance criteria:
  - Given two developers, one with two running agents and one with one planned job, when the orchestrator opens the agents at work, then the first shows 2 agents working and the second shows 0, with the planned job under them.
  - Given a running job, when it shows, then its issue, model and tokens used so far show beside it.
  - Given Garura reports a new token count, when the orchestrator looks, then the new count shows without her asking.
  - Must never: a job shows in a state Garura does not track.
  - Must never: seeing the agents at work starts, stops or changes a job.
- Example: A studio's orchestrator sees Developer A with 2 agents working on the checkout and search issues, and Developer B with none working and one task planned.

## Sources
- statement-2026-12-15.md:1, 7-8
- statement-2026-12-15-b.md:1
- statement-2026-12-15-c.md:1

# Feature: Assign a tracker issue to a developer

Serves: bi-4   ·   Stage: confirmed - 2026-12-15

## Intent
The orchestrator picks an issue of the connected tracker and gives it to a developer's agents, without leaving Argus.

## Context
- Who: the orchestrator (statement-2026-12-15-b.md:1), known by the name set where Argus runs.
- Depends on: A1, A5, A17, A18, A19
- Read first: bi-4; rules of cap-assign-work
- Out of scope: changing the issue in the tracker; taking an assignment back; what the agents do once they have it (fn-see-agents-at-work).

## Expectation
- What the person sees and enters: the open issues of the connected tracker, each with its number, title and the developer it is assigned to, if any; and the developers who have an Argus agent. She picks one issue and one developer.
- When it is refused:
  - Assign an issue > the issue is assigned already
  - Assign an issue > the developer has no Argus agent
  - Assign an issue > the tracker cannot be reached
- What the product keeps: an Assignment, with the issue, the developer, who assigned it and when.
- What it sends: nothing; the developer's Argus agent asks for it (statement-2026-12-15.md:8).
- Rules: rules 3 and 5 of cap-assign-work.
- Acceptance criteria:
  - Given an unassigned issue and a developer with an Argus agent, when the orchestrator assigns it, then Argus keeps the Assignment with her name and the time, and shows the issue under that developer.
  - Given an issue already assigned, when she assigns it again, then it is refused and the first Assignment stands.
  - Given a developer with no Argus agent, when she picks them, then it is refused.
  - Must never: assigning an issue changes it in the tracker.
  - Must never: one issue is held as assigned to two developers.
- Example: In the morning the orchestrator of a studio assigns the issue "Checkout loses the basket", to Developer A; it shows under Developer A as assigned, not taken yet.

## Sources
- statement-2026-12-15-c.md:1
- statement-2026-12-15-b.md:1

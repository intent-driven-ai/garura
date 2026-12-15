# Feature: Register an Argus agent

Serves: bi-4   ·   Stage: confirmed - 2026-12-15

## Intent
Each developer's Argus agent asks Argus, in the background, to register it, and gets its claims at once when Argus knows it, or once it is approved.

## Context
- Who: a developer's Argus agent, known by its own ID (statement-2026-12-15-d.md:2), set up apart from Garura (statement-2026-12-15-g.md:3); no person acts here.
- Depends on: A14, A15
- Read first: rules 1 and 2 of cap-assign-work; fn-pre-approve-an-agent; fn-approve-an-agent
- Out of scope: pre-approving an agent (fn-pre-approve-an-agent); approving a waiting agent (fn-approve-an-agent); taking work (fn-take-assigned-work).

## Expectation
- What the person sees and enters: nothing (statement-2026-12-15-d.md:2).
- When it is refused:
  - Register an agent > Argus cannot be reached
- What the product keeps: the Argus agent, its state and claims, and for an unknown agent its handshake and registration events, as DATA.md says (statement-2026-12-15-e.md:1).
- What it sends: to the agent that asked, and no other, its claims, or access to its registration event queue (statement-2026-12-15-e.md:1).
- Rules: rules 1 and 2 of cap-assign-work.
- Acceptance criteria:
  - Given an admin pre-approved the agent, when it asks to register with its ID, then Argus accepts it and gives its claims, and the developer did nothing.
  - Given Argus does not know the agent, when it asks to register, then Argus keeps a handshake and gives it access to its registration event queue, and no claims.
  - Given a waiting agent is approved, when it reads its registration event queue, then it finds its claims.
  - Given Argus cannot be reached, when the agent asks, then Garura's work goes on and the agent asks again later.
  - Must never: an agent gets the claims of another agent.
  - Must never: an agent Argus does not know gets claims before it is approved.
- Example: Developer C runs the prompt her team lead gave her; her agent registers with the ID in it and gets its claims at once. Developer B sets up Garura and his agent with no pre-approval; his agent waits until it is approved.

## Sources
- statement-2026-12-15-g.md:3
- statement-2026-12-15-f.md:3-11
- statement-2026-12-15-e.md:1
- statement-2026-12-15-d.md:2
- statement-2026-12-15.md:8

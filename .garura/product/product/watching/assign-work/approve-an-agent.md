# Feature: Approve a waiting Argus agent

Serves: bi-4   ·   Stage: confirmed - 2026-12-15

## Intent
An Argus agent that Argus did not know when it asked to register is approved, so it gets its claims and can take its developer's work; for now Argus approves it by itself, at once.

## Context
- Who: an admin approves (statement-2026-12-15-f.md:4); for now no person acts, and Argus approves on its own (statement-2026-12-15-f.md:4).
- Depends on: A5
- Read first: bi-4; rule 1 of cap-assign-work; fn-claim-agent-rights; fn-pre-approve-an-agent
- Out of scope: an admin approving a waiting agent by hand, which is not built now (statement-2026-12-15-f.md:4); refusing a waiting agent, which nobody asked for.

## Expectation
- What the person sees and enters: nothing; approval is automatic for now (statement-2026-12-15-f.md:4).
- When it is refused:
  - Approve an agent > the agent no longer waits
- What the product keeps: on the Argus agent, its state, its claims, that it was approved automatically and when; a registration event that holds the claims (statement-2026-12-15-e.md:1, statement-2026-12-15-f.md:3-4).
- What it sends: nothing to the machine; the claims wait in the agent's registration event queue until the agent reads it (statement-2026-12-15-e.md:1, statement-2026-12-15.md:8).
- Rules: rules 1 and 5 of cap-assign-work.
- Acceptance criteria:
  - Given an agent starts to wait for approval, when Argus approves it automatically, then Argus keeps that it was approved automatically and when, and puts its claims in its registration event queue.
  - Given an agent already approved, when it is approved again, then nothing changes.
  - Must never: a waiting agent gets claims before it is approved.
  - Must never: approving one agent gives claims to another.
  - Must never: an automatic approval is kept as if a person gave it.
- Example: Developer B sets up Garura and an Argus agent with no pre-approval; their agent waits, Argus approves it at once, and the agent then reads its three claims.

## Sources
- statement-2026-12-15-f.md:3-4
- statement-2026-12-15-e.md:1
- statement-2026-12-15.md:8

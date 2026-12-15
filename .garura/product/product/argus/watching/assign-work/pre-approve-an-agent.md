# Feature: Pre-approve an Argus agent for a new developer

Serves: bi-4   ·   Stage: confirmed - 2026-12-15

## Intent
An admin onboarding a new developer pre-approves their Argus agent, so that Argus knows it and accepts it at once when it registers, with no wait.

## Context
- Who: an admin, for example the team lead a new developer asks for access to Garura (statement-2026-12-15-f.md:5, 9), known by the name set where Argus runs (A1).
- Depends on: A1, A5
- Read first: bi-4; rule 1 of cap-assign-work; fn-claim-agent-rights
- Out of scope: installing Garura, the Phoenix memory tool and the Argus agent, which the prompt does on the developer's machine (statement-2026-12-15-f.md:9); approving an agent that was not pre-approved (fn-approve-an-agent).

## Expectation
- What the person sees and enters: the name of the developer the agent is for. She gets back the agent's ID and a prompt for the developer to run, naming the ID and this Argus, made by Argus (statement-2026-12-15-f.md:7, 9, 11, statement-2026-12-15-g.md:15).
- When it is refused:
  - Pre-approve an agent > no developer name is given
- What the product keeps: an Argus agent, pre-approved, with its ID, its developer's name, its claims, who pre-approved it and when (statement-2026-12-15-f.md:3, 5, 11).
- What it sends: nothing; the admin gives the prompt to the developer herself (statement-2026-12-15-f.md:9).
- Rules: rules 1, 2 and 5 of cap-assign-work.
- Acceptance criteria:
  - Given the admin gives Developer C's name, when she pre-approves an agent, then Argus keeps a pre-approved agent with a new ID and gives her a prompt that names that ID and this Argus.
  - Given a pre-approved agent asks to register with its ID, when Argus checks it, then Argus accepts it at once and gives its claims.
  - Must never: two agents share one ID.
  - Must never: a pre-approved ID registers an agent under another developer's name.
- Example: Developer C joins a studio and asks the team lead for access to Garura. The team lead pre-approves an agent for her and passes on the prompt; she runs it, Garura and her Argus agent are set up, and her agent is accepted the moment it registers.

## Sources
- statement-2026-12-15-g.md:15
- statement-2026-12-15-f.md:3-11

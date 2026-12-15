# Feature: Take the work assigned to a developer

Serves: bi-4   ·   Stage: confirmed - 2026-12-15

## Intent
A developer's Argus agent takes their assigned issues in the background into a queue on their machine, where each waits until the developer asks.

## Context
- Who: the developer's Argus agent (fn-claim-agent-rights); the developer, who asks in their own words (statement-2026-12-15-d.md:1).
- Depends on: A14, A15, A20
- Read first: bi-4; rules 1, 2, 4 and 6 of cap-assign-work
- Out of scope: starting work on its own (rule 6); reporting jobs (fn-report-agent-jobs).

## Expectation
- What the person sees and enters: nothing until the developer asks an agent to pick up the next work, or asks their Argus agent what it got.
- When it is refused:
  - Take assigned work > the agent lacks the claim to read the event queue
  - Take assigned work > nothing is assigned
- What the product keeps: the Assignment moves to taken, with when; the Argus agent keeps it in the queue (statement-2026-12-15-d.md:2).
- What it sends: each Assignment not taken yet, to the Argus agent that asked.
- Rules: rules 1, 2, 4 and 6 of cap-assign-work.
- Acceptance criteria:
  - Given an issue assigned to Developer A, when their Argus agent asks, then it gets the issue into Developer A's queue and Argus holds it as taken.
  - Given a taken Assignment, when the agent asks again, then it gets nothing new.
  - Given two issues in the queue, when Developer A asks to pick up the next work, then an agent starts on the one assigned first (A20).
  - Given Developer A asks their Argus agent what it got, then it shows the events it keeps.
  - Given Argus cannot be reached, then running work and the queue go on unchanged.
  - Must never: an Argus agent gets another developer's issue.
  - Must never: Argus sends work before the agent asks.
  - Must never: an agent starts on a taken issue before its developer asks.
- Example: "Checkout loses the basket", assigned to Developer A, waits in their queue until they open a new thread and ask for the next work.

## Sources
- statement-2026-12-15-f.md:3
- statement-2026-12-15-c.md:1
- statement-2026-12-15-d.md:1-2
- statement-2026-12-15.md:8

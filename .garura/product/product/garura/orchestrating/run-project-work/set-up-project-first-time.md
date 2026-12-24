# Feature: Set up a project the first time

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
The first time a person runs a project's work, an order for it is proposed, so that Next does not stay empty [1].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [1].
- Depends on: A14, A17, A18, A26.
- Read first: Open the panel on all of a project's work; Show the groups of work in their order.
- Out of scope: starting any of the work.

## Expectation
- What the person sees and enters: /view-orchestrator; then, in the chat, the issues proposed for Next, in order and each with why; then their yes, or what they change [1].
- When it is refused:
  - Set up a project's work > no session is at work and no issue is open
- What the product keeps: the new list and notes of the project [2].
- What it sends: nothing.
- Rules:
  - The first time is when the project has no list yet [2]. It reads the project, its open sessions, its branches and its open issues [1].
  - It fills Next alone, and Later where the person says so. Now, Reported lately and Done lately show before it and without it [4].
  - The order it proposes is the one of the project's rule for Next, else Garura's own (Q35).
  - Until the yes, the proposed issues stand under Reported lately [3]. The yes puts them in Next [1].
- Acceptance criteria:
  - Given a project with two sessions at work and five open issues, when /view-orchestrator is typed for the first time, then both sessions stand in Now by themselves [4] and an order for Next is proposed [1]
  - Given that proposal, when the person says yes, then those issues stand in Next in that order [1]
  - Given that proposal, when the person says "yes, but not #24", then #24 stays under Reported lately [3]
  - Must never: an issue enters Next before the person's yes [1]
  - Must never: the set-up starts a piece of work or writes in an issue [1]
- Example: Ravi types /view-orchestrator in the clinic's project for the first time. Now shows #14 and #15, and the chat proposes #17 with #19, then #20. He says yes, and Next holds them.

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:533-535
- [3] person: interview-2026-12-24.md:1
- [4] person: statement-2026-12-24-parts.md:1

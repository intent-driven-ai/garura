# Feature: Have finished work reviewed with fresh eyes

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
Work is called ready only after its own session has tested it and reviewers who did not make it have read it [1] [2].

## Context
- Who: the executor, the session that has the work; the person reads the outcome there [1].
- Depends on: A14, A17.
- Read first: Hand a group of work to a session of its own.
- Out of scope: the merge; how /review-work gives its verdict.

## Expectation
- What the person sees and enters: nothing to enter; in the executor's session, what was tested, who reviewed and what is open [1]. While a review runs, the panels show it [3].
- When it is refused:
  - Have finished work reviewed > a test fails or a finding must be fixed
- What the product keeps: nothing beside what the commands keep.
- What it sends: to each reviewer, the change and what it must meet [2].
- Rules:
  - The executor brings in the newest base and runs the project's checks before the reviews [4].
  - It starts the reviewers inside its own session, in the roles that exist: code, security, test coverage and fresh eyes [5]. Each starts fresh, without the executor's reasoning [2].
  - Work with a plan is reviewed by /review-work [6]. That opens the pull request, so it needs the person's word or their standing yes [7].
  - The executor puts right what must be fixed [1], and new reviewers look at what changed [2].
- Acceptance criteria:
  - Given built work that no reviewer has read, when the person asks, then they are told it is not ready [2]
  - Given a failing test, when the executor runs the checks, then the work is not ready and the person reads what failed [1]
  - Given work that was reviewed, when the executor changes it again, then a fresh reviewer reads the change before it lands [2]
  - Must never: an executor reviews its own work [2]
  - Must never: the session that runs the project's work tests or reviews it [1]
- Example: The session of #17 has built it. One of the clinic's tests fails; it fixes that and starts a code reviewer, who finds a missing message. That is put right and read again, and Ravi reads that #17 is ready.

## Sources
- [1] person: statement-2026-12-25-who-does-what.md:3
- [2] person: statement-2026-12-25-who-does-what.md:5
- [3] person: statement-2026-12-25-who-does-what.md:15
- [4] person: statement-2026-12-25-who-does-what.md:11
- [5] person: statement-2026-12-25-who-does-what.md:10
- [6] document: view-executor-definition-and-design.md:527
- [7] document: view-executor-definition-and-design.md:383-384

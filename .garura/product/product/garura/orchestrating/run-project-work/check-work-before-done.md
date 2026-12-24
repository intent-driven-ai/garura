# Feature: Check what a worker hands back before calling it done

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
The person hears that work is ready only after the session that runs the work has checked it itself [1].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [1].
- Depends on: A14, A17, A34.
- Read first: Hand a group of work to a session of its own.
- Out of scope: putting right what a check found; the merge.

## Expectation
- What the person sees and enters: nothing to enter when a worker is done (Q41); then, in the chat, what was checked, what holds and what does not [1].
- When it is refused:
  - Check finished work > a check fails
- What the product keeps: in the list, that the work is checked, and on which state of the change.
- What it sends: what failed, to the session that has the work (A34).
- Rules:
  - It reads the change against what was agreed in the brief [2].
  - It runs every check of the project on the branch as it would land [2].
  - It has the work reviewed with fresh eyes, by /review-work [3]. That opens the pull request, so it needs the person's word or their standing yes [4].
  - A change made after the check needs the check again [2].
- Acceptance criteria:
  - Given a worker that says it is done, when the checks have not run, then the person is told it is being checked, not that it is done [1]
  - Given a failing test the worker did not name, when the work is checked, then it is not ready and the person reads what failed [1]
  - Given work that passed, when the worker changes it again, then it is checked again before it lands [2]
  - Must never: work is called done on the worker's word [1]
  - Must never: the session that checks changes the work itself [5]
- Example: The worker of #17 says it is done. The session runs the clinic's tests on the branch as it would land; one fails, the worker gets it back, and Ravi reads "#17 is not ready to land" with the test's name.

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:522-523
- [3] document: view-executor-definition-and-design.md:527
- [4] document: view-executor-definition-and-design.md:383-384
- [5] document: view-executor-definition-and-design.md:382

# Feature: Have finished work reviewed with fresh eyes

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
Work is called ready only after its own session has tested it and reviewers who did not make it have read it [1] [2].

## Context
- Who: the executor, the session that has the work [1].
- Depends on: A14, A17.
- Read first: fn-hand-out-work.
- Out of scope: the merge; how /review-work decides.

## Expectation
- What the person sees and enters: nothing to enter; in the executor's session, what was tested, who reviewed and what is open [1]. While a review runs, the panels show it [3].
- When it is refused:
  - Have finished work reviewed > a test fails or a finding must be fixed
- What the product keeps: only what the commands keep.
- What it sends: to each reviewer, the change and what it must meet [2].
- Rules:
  - Before the reviews, the executor brings in the newest base [3] and runs the tests its change touches, or the whole suite when the project's settings ask, also when no Garura command does the work [5].
  - It starts the reviewers in its own session: code, security, test coverage and fresh eyes [3], each fresh, without the executor's reasoning [2].
  - /review-work reviews work with a plan, and a fix without one, which it holds to the defect as reported [6]. It opens the pull request, so it needs the person's word or standing yes [4] [6].
  - The executor puts right what must be fixed [1].
- Acceptance criteria:
  - Given built work that no reviewer has read, when the person asks, then they are told it is not ready [2]
  - Given a failing test, when the executor runs it, then the work is not ready and the person reads what failed [1]
  - Given reviewed work, when the executor changes it, then a fresh reviewer reads the change before it lands [2]
  - Given settings that ask for the whole suite, when no Garura command does the work, then it still runs before the reviews [5]
  - Must never: an executor reviews its own work [2]
  - Must never: the session that runs the project's work tests or reviews it [1]
- Example: A clinic's test fails; the session of #17 fixes it. A reviewer finds a missing message; once fixed and read again, #17 is ready.

## Sources
- [1] person: statement-2026-12-25-who-does-what.md:3
- [2] person: statement-2026-12-25-who-does-what.md:5
- [3] person: statement-2026-12-25-who-does-what.md:10-11, 15
- [4] document: view-executor-definition-and-design.md:383-384, 527
- [5] person: learned-1216-2026-12-26.md:7
- [6] person: learned-1206-2026-12-26.md:5

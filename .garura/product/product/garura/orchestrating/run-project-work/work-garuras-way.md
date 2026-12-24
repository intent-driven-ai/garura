# Feature: Run the work Garura's way in any project

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
A person who starts in a new project gets the whole way of running work at once, and teaches it nothing [1].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [1].
- Depends on: A14.
- Read first: the capability's rules.
- Out of scope: what is particular to one project; the steps inside a Garura command.

## Expectation
- What the person sees and enters: nothing to enter; asked how work is run here, the session names these steps.
- When it is refused: nothing is refused.
- What the product keeps: nothing; the way of working is part of Garura, laid with the panel [1].
- What it sends: nothing.
- Rules:
  - Each piece of work goes the same way, and each step waits for the person where the step says so [1]:
    1. One group of issues has one session of its own, with a brief.
    2. The worker shows its design, and builds nothing before the person's typed yes [2].
    3. The worker uses Garura's own command for each phase [1].
    4. The worker tests its work, starts reviewers who did not make it, and puts right what they find [4] [5].
    5. The worker lands it on the person's word, does what follows a merge and closes its issues [4].
  - A project's notes add to these steps; without notes the steps hold whole [1].
- Acceptance criteria:
  - Given a project Garura was installed in today, with no notes, when the person has a group started, then it gets its own session and a brief, as in any other project [1]
  - Given a worker whose design is shown, when the person has not said yes, then nothing is built [2]
  - Given a phase that a Garura command does, when the worker reaches it, then it uses that command [1]
  - Must never: the session that runs the work changes the project's code or pages [3], or tests, reviews or merges [4]
  - Must never: a Garura command is changed so that this works [1]
- Example: Ravi installs Garura in the pharmacy's project and types /view-orchestrator. He says "start #3", and #3 gets a session and a brief as at the clinic; its worker shows the design first.

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:521-525
- [3] document: view-executor-definition-and-design.md:382
- [4] person: statement-2026-12-25-who-does-what.md:3
- [5] person: statement-2026-12-25-who-does-what.md:5

# Feature: Tell the person first what waits on them

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
A person hears first what only they can move, and what it holds up [1].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [1].
- Depends on: A14.
- Read first: Show who each piece of work waits on.
- Out of scope: what the panel shows; answering for the person.

## Expectation
- What the person sees and enters: nothing to enter, or "where are we?"; then, in the chat, what waits on them and what each holds up, then what is next, then what is done [1] [2].
- When it is refused: nothing is refused.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - What waits on the person: a worker's question, a design to approve, ready work that waits for their word [1] [2]. Each is answered in the session that has the work [4].
  - Each names the issue with what it is about, and the work it holds up [1].
  - With nothing waiting on them, it says so first [2].
  - A worker's question is told as the worker asked it, whole [3].
- Acceptance criteria:
  - Given a question of #14 that holds up the reminder, when the person asks where things stand, then that question comes first and the reminder is named as held up [1]
  - Given ready work that waits for a word, when the session reports, then it stands before anything that is done [2]
  - Given nothing that waits on the person, when the session reports, then it says so and goes on with what is next [2]
  - Must never: the session answers a worker's question for the person [3]
  - Must never: finished work is told before what waits on the person [2]
- Example: "Waits on you: #14, booking online, asks whether a patient may cancel on the same day; the reminder waits for it. Next: #17 and #19. Done: #22."

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:525
- [3] document: view-executor-definition-and-design.md:386
- [4] person: statement-2026-12-25-who-does-what.md:3

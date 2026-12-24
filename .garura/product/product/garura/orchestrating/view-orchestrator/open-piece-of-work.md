# Feature: Open a piece of work to see all of it

Recommended: R81, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person gets the whole of one piece of work without going to its session [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [2].
- Depends on: A14.
- Read first: Move through the panel by keyboard or click.
- Out of scope: answering its question, which the person does in the session that asks.

## Expectation
- What the person sees and enters: Enter on a piece of work; then its business intent, the whole question it asks, the session's name, what waits for it, a review that runs [12], and its phase with the count, such as "Code, 4 of 11" [3].
- When it is refused: nothing is refused.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - The keys are those of the executor's panel [4] [5].
  - The phase comes from the issue's folder, so that session need not have a panel open [6].
  - It says in words which parts of the model are there and which are missing [7].
  - When the issue's line and its plan name different features, it shows both [8].
- Acceptance criteria:
  - Given a session with no panel open, when its work is opened, then its phase and count show [6]
  - Given an issue whose line and plan name different features, when it is opened, then both show [8]
  - Given an issue that serves a second intent, when it is opened, then that intent shows [9]
  - Must never: opening a piece of work opens the executor's panel in the session that does the work [10]
  - Must never: the panel answers the question it shows [11]
- Example: Ravi presses Enter on #14 and reads the whole question on same-day cancelling, that the reminder waits for it, and "Code, 4 of 11".

## Sources
- [1] document: view-executor-definition-and-design.md:443-445
- [2] document: view-executor-definition-and-design.md:370-372
- [3] document: view-executor-definition-and-design.md:443-444
- [4] document: view-executor-definition-and-design.md:443
- [5] document: view-executor-definition-and-design.md:546
- [6] document: view-executor-definition-and-design.md:444-445
- [7] document: view-executor-definition-and-design.md:437-438
- [8] document: view-executor-definition-and-design.md:477-478
- [9] document: view-executor-definition-and-design.md:484-485
- [10] document: view-executor-definition-and-design.md:547
- [11] document: view-executor-definition-and-design.md:590
- [12] person: statement-2026-12-25-who-does-what.md:15

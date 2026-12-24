# Feature: Show who each piece of work waits on

Recommended: R81, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees first what waits on them, then what an agent works on and what is held up [1] [2].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [3].
- Depends on: A14.
- Read first: Show the work of now under the business intent it serves.
- Out of scope: the tasks inside a piece of work.

## Expectation
- What the person sees and enters: nothing to enter; "Now (2), 1 waiting on you"; each piece in its colour, and under it the question it asks or what it does [4].
- When it is refused: nothing is refused.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - Purple: an agent works on it. A diamond in place of the dot: it is being checked, reviewed or merged [5].
  - Yellow: it waits on the person. Red: another issue's work holds up its started session. Light blue: held up too, with no session yet, so only queued in Now; nothing else is light blue [11] [13]. Pink: the business intent of started work, so only in Now [6] [12].
  - A tree that holds something waiting on the person comes first, and the count beside "Now" says how many do [1].
- Acceptance criteria:
  - Given a chain that holds something waiting on the person, when the panel shows, then it comes first and the count says so [7]
  - Given an issue that other work holds up, when it shows under that work, then it is red with a session [8] and light blue without one [13]
  - Given work that is built, when it is checked, then it is purple with a diamond until it has landed [9]
  - Must never: work waiting for other work is red before its session has started [13]
  - Must never: a piece of work shows as landed while its checks still run [9] [10]
- Example: #14 is yellow and asks a question; #15 is purple. The tree of #14 stands on top.

## Sources
- [1] document: view-executor-definition-and-design.md:422-423
- [2] document: view-executor-definition-and-design.md:427-433
- [3] document: view-executor-definition-and-design.md:370-372
- [4] document: view-executor-definition-and-design.md:390-400
- [5] document: view-executor-definition-and-design.md:430
- [6] document: view-executor-definition-and-design.md:429-433
- [7] document: view-executor-definition-and-design.md:569
- [8] document: view-executor-definition-and-design.md:578
- [9] document: view-executor-definition-and-design.md:575
- [10] document: view-executor-definition-and-design.md:589
- [11] person: statement-2026-12-24-next.md:16
- [12] person: statement-2026-12-24-next-colour.md:1
- [13] person: statement-2026-12-24-review.md:1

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
  - Violet: an agent works on it [14]. A running review shows under its work: who reviews, for how long [15].
  - Yellow: it waits on the person. Work built on another's code that has not landed says so: "Needs #7 on main: it is built on its code" [16]. It is violet while it still builds, coral once it only waits [16], and sky blue with no session yet [11] [13]. An intent is cyan: that is a level and no state [14].
  - A tree that holds something waiting on the person comes first, and the count beside "Now" says how many do [1].
- Acceptance criteria:
  - Given a chain that holds something waiting on the person, when the panel shows, then it comes first and the count says so [7]
  - Given work built on #7, which has not landed, when it shows, then it says so, violet or coral [16]
  - Given a code reviewer at work for 4 minutes on #15, when the panel shows, then "Review: code reviewer, 4 min" stands under #15 [15]
  - Must never: work waiting for other work is coral before its session has started [13]
  - Must never: a piece of work shows as landed while its checks still run [10]
- Example: #14 is yellow and asks a question; #15 is violet. The tree of #14 stands on top.

## Sources
- [1] document: view-executor-definition-and-design.md:422-423
- [2] document: view-executor-definition-and-design.md:427-433
- [3] document: view-executor-definition-and-design.md:370-372
- [4] document: view-executor-definition-and-design.md:390-400
- [7] document: view-executor-definition-and-design.md:569
- [10] document: view-executor-definition-and-design.md:589
- [11] person: statement-2026-12-24-next.md:16
- [13] person: statement-2026-12-24-review.md:1
- [14] document: statement-2026-12-24-colours.md:1
- [15] person: statement-2026-12-25-who-does-what.md:15
- [16] person: statement-2026-12-25-who-does-what.md:14

# Feature: List what landed, what was reported and what is left for later

Recommended: R81, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees what is behind them, and what is known but not in the order yet [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [2].
- Depends on: A14, A24, A25, A31, A37, A38.
- Read first: the capability's rules; List what comes next as a tree of intents.
- Out of scope: Now, Next and Drift.

## Expectation
- What the person sees and enters: in the chat, what to leave for Later [8]; "Done lately", "Reported lately" and "Later", each with its count [3].
- When it is refused: nothing is refused.
- What the product keeps: what is left for later, and each report's harm, in the orchestrator's list [4] [8].
- What it sends: nothing.
- Rules:
  - Done lately is green; Later is grey [1].
  - Done lately holds the last 7 days, each piece of work once (A37), never from the list [9].
  - A report is an open issue in the tracker that is in no other group (A25). The latest 7 show, in grey [1]. Red means that it stops a person's work, and nothing else [8].
  - Until its harm is known, one stays grey (A31).
  - Later holds what the person left for another time (A24) [8]. Its issues show I, C and F, as in Now and Next [5].
- Acceptance criteria:
  - Given an issue closed this week that the list never held, when the panel shows, then it stands under Done lately in green [9] [1]
  - Given nine reported issues, when the panel shows, then the latest 7 stand under Reported lately [1]
  - Given a report the person says to leave for later, when the panel shows, then it stands under Later with its I, C and F [8] [5]
  - Given a report that stops a person's work and has no priority, when the panel shows, then it is red [8]
  - Must never: a report is red because of its priority in the tracker [8]
  - Must never: the panel starts work on a report [7]
- Example: Under Done lately Ravi sees "Reminders are sent once (#22)"; under Reported lately, "Reminders have stopped (#26)" in red.

## Sources
- [1] document: view-executor-definition-and-design.md:440-441
- [2] document: view-executor-definition-and-design.md:370-372
- [3] document: view-executor-definition-and-design.md:412-417
- [4] document: view-executor-definition-and-design.md:371
- [5] document: view-executor-definition-and-design.md:436
- [7] person: statement-2026-12-24-panels.md:1
- [8] person: interview-2026-12-24.md:1
- [9] person: statement-2026-12-24-parts.md:1

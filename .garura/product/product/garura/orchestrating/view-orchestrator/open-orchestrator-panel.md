# Feature: Open the panel on all of a project's work

Recommended: R81, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees all of a project's work across its sessions when they ask for it, and opening the panel changes none of it [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [2].
- Depends on: A14, A16, A17.
- Read first: the capability's rules; Set up a project the first time.
- Out of scope: starting, checking and merging work [1].

## Expectation
- What the person sees and enters: /view-orchestrator; then the side panel with Now, Drift, Next, Done lately, Reported lately and Later, each with its count [3].
- When it is refused:
  - Open the orchestrator panel > the session does a piece of work
  - Show the project's work > an issue is not found
- What the product keeps: the list and the notes [4].
- What it sends: nothing.
- Rules:
  - Now, Reported lately and Done lately fill at once, before anything is asked [10].
  - It checks the list against the branches, the sessions and the issues [4].
  - With no list yet, the first set-up proposes an order for Next [9].
  - A session has the orchestrator panel or the executor panel, never both; opening one never opens the other [5] (A16).
- Acceptance criteria:
  - Given a list whose first issue has merged since, when the panel opens, then that issue stands under Done lately [4]
  - Given a project where the orchestrator was never opened, with a session at work, open issues and an issue closed this week, when the person types /view-orchestrator, then Now, Reported lately and Done lately show them, before anybody is asked anything [10]
  - Given a listed issue that is not where the project's setting says, when the panel shows, then it says so and names the setting [8]
  - Must never: opening the panel starts, checks or lands a piece of work, or writes in an issue [1]
  - Must never: anything is read or opened before the command is typed [6]
  - Must never: another project's session is listed [7]
- Example: Ravi has three clinic sessions. In a fourth he types /view-orchestrator and reads "Now (3), 1 waiting on you".

## Sources
- [1] person: statement-2026-12-24-panels.md:1
- [2] document: view-executor-definition-and-design.md:370-372
- [3] document: view-executor-definition-and-design.md:390-418
- [4] document: view-executor-definition-and-design.md:518
- [5] document: view-executor-definition-and-design.md:546-547
- [6] document: view-executor-definition-and-design.md:567
- [7] document: view-executor-definition-and-design.md:588
- [8] person: interview-2026-12-24.md:1
- [9] person: statement-2026-12-24-review.md:1
- [10] person: statement-2026-12-24-parts.md:1

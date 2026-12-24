# Feature: Set up an issue the first time the panel opens on it

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
The panel sets the issue's work up at once, so it is never blank [1] [14].

## Context
- Who: the product, for the person at the panel [1].
- Depends on: A14, A17, A18.
- Read first: Open the panel on the issue a session works on.
- Out of scope: work no command did; starting a command [14].

## Expectation
- What the person sees and enters: "Setting up", then the phases and the tasks [2].
- When it is refused:
  - Set up an issue > the phase is not clear
  - Set up an issue > the issue is not found
- What the product keeps: the executor's notes of the issue [3].
- What it sends: nothing.
- Rules:
  - It reads the issue, what commands left, the plan, the pull request and the conversation [4]. A running command, or what earlier ones left, sets the phase. With nothing done, a feature starts in Product and a bug in Code [5]; a bug's report is its Product phase [6].
  - It lays down the usual tasks of this phase and the later ones, the done ones ticked [7] [14].
  - It looks only where the project's setting says [13]; an issue not found there keeps nothing, and the session's work still shows (A18).
- Acceptance criteria:
  - Given a bug, when the panel opens, then Spec and Design show "not needed" and the next command is /fix-work [8]
  - Given an approved spec and no design, when the panel first opens, then Product and Spec are done and Design's usual tasks are planned [9]
  - Given issues kept as files and #14 only on GitHub, when the panel opens on #14, then it says so and names the setting [13]
  - Must never: setting up starts a command [14]
  - Must never: an issue's kind alone decides the phase of work already begun [11], or an issue with notes is set up again [12]
- Example: #22, "Reminder sent twice", is a bug with nothing done. The panel opens in Code and names /fix-work.

## Sources
- [1] document: view-executor-definition-and-design.md:56
- [2] document: view-executor-definition-and-design.md:72
- [3] document: view-executor-definition-and-design.md:70
- [4] document: view-executor-definition-and-design.md:59-61
- [5] document: view-executor-definition-and-design.md:63-64
- [6] document: view-executor-definition-and-design.md:45
- [7] document: view-executor-definition-and-design.md:68-69
- [8] document: view-executor-definition-and-design.md:338
- [9] document: view-executor-definition-and-design.md:339, 350-351
- [11] document: view-executor-definition-and-design.md:65-67
- [12] document: view-executor-definition-and-design.md:75
- [13] person: interview-2026-12-24.md:1
- [14] person: statement-2026-12-24-review.md:1

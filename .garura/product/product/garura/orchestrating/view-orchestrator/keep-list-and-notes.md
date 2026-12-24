# Feature: Keep the list and the notes in the person's own profile

Recommended: R81, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
The order of the work and the person's own words last from session to session, and never reach a repository that may be public [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [2].
- Depends on: A14.
- Read first: Open the panel on all of a project's work.
- Out of scope: the executor's notes of an issue.

## Expectation
- What the person sees and enters: nothing to enter; the list and the notes as they were left [3].
- When it is refused: nothing is refused.
- What the product keeps: one list and one page of notes for each project, outside the repository: the work in Next and Later in its order, which session got what was handed out, the person's own words, the project's checks and standing yeses [6], and the session ids [4] [1].
- What it sends: nothing.
- Rules:
  - The list is no source for Now, Reported lately or Done lately [11].
  - The panel writes only these; no command's file, issue or part of the project is changed [5].
  - The list and the notes of the person's local orchestrator carry over as they are [7].
  - The person's local panel is retired once Garura's orchestrator works, which one real piece of work shows from its brief to its landing [8]; the local command that runs the work, only when running a project's work does its work too [6]. Each goes on the person's yes [8].
- Acceptance criteria:
  - Given the list and notes of the local orchestrator, when this panel opens for the first time, then they are there [9]
  - Given a list left yesterday and no change since, when the panel opens today, then the same work stands in the same order [10]
  - Must never: the list, the notes or a session id is written into the repository [1]
  - Must never: the local panel or command is retired before the person's yes [8]
- Example: Ravi kept eleven pieces of work to come in his local list. On his first /view-orchestrator all eleven stand there with his notes.

## Sources
- [1] document: view-executor-definition-and-design.md:533-534
- [2] document: view-executor-definition-and-design.md:370-372
- [3] document: view-executor-definition-and-design.md:533
- [4] document: view-executor-definition-and-design.md:371
- [5] person: statement-2026-12-24-panels.md:1
- [6] person: statement-2026-12-24-review.md:1
- [7] document: view-executor-definition-and-design.md:535
- [8] document: view-executor-definition-and-design.md:556-557
- [9] document: view-executor-definition-and-design.md:579
- [10] document: view-executor-definition-and-design.md:518
- [11] person: statement-2026-12-24-parts.md:1

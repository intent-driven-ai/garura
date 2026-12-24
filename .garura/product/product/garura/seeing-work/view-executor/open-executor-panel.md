# Feature: Open the panel on the issue a session works on

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees their session's work as phases and tasks when they ask, and nothing happens before [1].

## Context
- Who: the person whose session does the work, at the coding tool in the project [2].
- Depends on: A14, A17, A32.
- Read first: the capability's rules.
- Out of scope: what the panel shows, which the other features hold.

## Expectation
- What the person sees and enters: /view-executor, alone or with an issue number; then the side panel, open on its summary [4], or on the list of its several issues [14].
- When it is refused:
  - Open the executor panel > the session has the orchestrator panel
- What the product keeps: nothing until the issue is known [5].
- What it sends: nothing.
- Rules:
  - The issue is the number typed, else the one of the running command's record, else the session's name, else the branch [3]. A session may have several (A32).
  - No issue is no refusal: the panel opens, says so in yellow with how to give one, and shows this session's work, which moves to the issue once there is one [6].
  - A session has the executor panel or the orchestrator panel, never both, and opening one never opens the other [7].
- Acceptance criteria:
  - Given no issue, when the panel opens, then it says so and how to give one [8]
  - Given the panel is open, when a command runs, then it leaves the same files as with the panel closed [9]
  - Given a closed panel and work that went on, when it opens again, then it has caught up [10]
  - Given a session with the orchestrator panel, when /view-executor is typed, then it says so and opens nothing [11]
  - Must never: a command runs and the panel, never opened in this session, reads or writes anything [12]
  - Must never: a closed panel goes on reading [13]
- Example: Priya's session works on #14. She types /view-executor and the panel opens on #14; she closes it, and nothing more is read.

## Sources
- [1] document: view-executor-definition-and-design.md:25-26
- [2] document: view-executor-definition-and-design.md:16-18
- [3] document: view-executor-definition-and-design.md:38-39
- [4] document: view-executor-definition-and-design.md:210
- [5] document: view-executor-definition-and-design.md:58
- [6] document: view-executor-definition-and-design.md:49
- [7] document: view-executor-definition-and-design.md:546-547
- [8] document: view-executor-definition-and-design.md:336
- [9] document: view-executor-definition-and-design.md:335
- [10] document: view-executor-definition-and-design.md:250-251
- [11] document: view-executor-definition-and-design.md:580
- [12] document: view-executor-definition-and-design.md:334
- [13] document: view-executor-definition-and-design.md:361
- [14] person: interview-2026-12-24.md:1

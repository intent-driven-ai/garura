# Feature: Put the phase right by naming it

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
When the panel has the phase wrong, the person names the right one and the panel keeps it [1].

## Context
- Who: the person whose session does the work, at the coding tool in the project [2].
- Depends on: A14, A17.
- Read first: Set up an issue the first time the panel opens on it.
- Out of scope: changing the state of a task.

## Expectation
- What the person sees and enters: /view-executor with a phase's name, as /view-executor design; or, inside a phase, the line "The work is in this phase" [1] [3].
- When it is refused:
  - Name the phase of the work > not a phase
- What the product keeps: the phase the person named, in the executor's notes [4].
- What it sends: nothing.
- Rules:
  - The two ways do the same [3].
  - The panel keeps the phase the person named, and never works out another in its place [5].
  - When the work itself moves, the panel follows: a command typed later shows in its own phase at once [7], and a bug /fix-work finds to be a new need or a design change goes back to Spec or Design [8] (Q32).
- Acceptance criteria:
  - Given a phase that is wrong, when the person types /view-executor design, then the panel shows Design and keeps it [4]
  - Given the panel open inside Design, when the person opens "The work is in this phase", then the work is in Design [3]
  - Must never: the panel puts back the phase it had worked out, on its own [5]
  - Must never: naming a phase stops or starts any work [6]
- Example: The panel shows #14 in Code because a small script was written. Priya types /view-executor design, and it shows Design while she goes on designing. Later she types /shape-work, and it shows Code.

## Sources
- [1] document: view-executor-definition-and-design.md:72-73
- [2] document: view-executor-definition-and-design.md:16-18
- [3] document: view-executor-definition-and-design.md:227
- [4] document: view-executor-definition-and-design.md:354
- [5] document: view-executor-definition-and-design.md:73
- [6] document: view-executor-definition-and-design.md:31-33
- [7] document: view-executor-definition-and-design.md:43
- [8] document: view-executor-definition-and-design.md:51-52

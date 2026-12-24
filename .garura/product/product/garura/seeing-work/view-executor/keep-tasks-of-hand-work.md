# Feature: Show the tasks of work that no command does

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
When no command does the work, the agent names the phase and keeps its tasks, so the person still sees them [1].

## Context
- Who: the agent of the session names the phase and keeps the tasks; the person sees them [1].
- Depends on: A14.
- Read first: Put the phase right by naming it.
- Out of scope: work a command does.

## Expectation
- What the person sees and enters: nothing to enter; the tasks the agent wrote down, in the phase it named, with "named by Claude" beside the phase [2].
- When it is refused:
  - Ask the agent to keep its tasks > a command does the work
- What the product keeps: the phase, each task, and when it started and ended [3] [4].
- What it sends: one short note to the agent, once: name the phase, keep its tasks in your task list in a few words each, mark each start and end, and none while a command runs [5].
- Rules:
  - The note goes at setup when the phase is not clear, or later, when work starts that no command does [6].
  - Each task is copied as the agent adds or finishes it [3].
  - Plain words that fit a command are no hand work: the agent picks the command and the panel follows it [7].
- Acceptance criteria:
  - Given work that no command does, when the agent writes its tasks down, then they show in the phase it named, also after they are finished [8]
  - Given a bug that a session designs by hand, when the panel opens, then the agent names the phase and the panel shows it, not Code [9]
  - Given a review the session started itself, when it runs, then it is a task: who reviews, how long, done when ended [12]
  - Must never: the agent gets the note while a command does the work [10]
  - Must never: the agent gets the note while the panel is closed [11]
- Example: Priya designs the fix of bug #22 by hand. The panel shows Design, "named by Claude", with "Compare two ways" done.

## Sources
- [1] document: view-executor-definition-and-design.md:261
- [2] document: view-executor-definition-and-design.md:72
- [3] document: view-executor-definition-and-design.md:270-271
- [4] document: view-executor-definition-and-design.md:277-278
- [5] document: view-executor-definition-and-design.md:263-268
- [6] document: view-executor-definition-and-design.md:263-264
- [7] document: view-executor-definition-and-design.md:46
- [8] document: view-executor-definition-and-design.md:347-348
- [9] document: view-executor-definition-and-design.md:352-353
- [10] document: view-executor-definition-and-design.md:264
- [11] document: view-executor-definition-and-design.md:25-26
- [12] person: statement-2026-12-25-who-does-what.md:15

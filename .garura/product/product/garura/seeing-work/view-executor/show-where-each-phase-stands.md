# Feature: Show where each of the six phases stands

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees at once where the issue is [1].

## Context
- Who: the person whose session does the work, at the coding tool in the project [2].
- Depends on: A14, A32.
- Read first: Show the state of each task.
- Out of scope: a phase's tasks.

## Expectation
- What the person sees and enters: nothing to enter; the issue's title, the six phases, each with state and count, what runs now and the next command [1].
- When it is refused: nothing is refused.
- What the product keeps: each phase with its state [3].
- What it sends: nothing.
- Rules:
  - A phase is done at its last yes or, with that stop off, its last task; Code, when the pull request is merged [4].
  - Not needed: this kind of work skips it. Skipped: a later phase is done, this left no record. Check again: an earlier phase changed since [5].
  - When /fix-work finds a new need, the work goes back to Spec; a design change, to Design [6].
  - Several issues are listed, each with phase and count; Enter opens one. A single issue opens straight on its phases [14].
  - With nothing running it says "Nothing is running." and the next command [7].
- Acceptance criteria:
  - Given a typed /design-tech, when it starts, then the panel shows Design within 2 seconds [8]
  - Given a spec changed after the plan's yes, when the panel shows, then Design and Code say "check again" [9]
  - Given a merged pull request and a checkpoint nobody ticked, when the panel shows, then Code is done and it reads never ticked [10]
  - Given a session on #17 and #19, when the panel opens, then both show, with phase and count [14]
  - Must never: a phase shows as done before its last yes, while its stop is on [4]
  - Must never: a skipped phase stops the work [12]
- Example: #14 reads: Product done, Spec in progress, "4 of 7 done, 3 left, 2 need you". Two issues read: "A default clinic (#17): Code, 4 of 6", "Send a reminder (#19): Code, 0 of 3".

## Sources
- [1] document: view-executor-definition-and-design.md:212
- [2] document: view-executor-definition-and-design.md:16-18
- [3] document: view-executor-definition-and-design.md:277
- [4] document: view-executor-definition-and-design.md:121-122
- [5] document: view-executor-definition-and-design.md:113-115
- [6] document: view-executor-definition-and-design.md:51-52
- [7] document: view-executor-definition-and-design.md:202-205
- [8] document: view-executor-definition-and-design.md:337
- [9] document: view-executor-definition-and-design.md:344
- [10] document: view-executor-definition-and-design.md:345-346
- [12] document: view-executor-definition-and-design.md:33
- [14] person: interview-2026-12-24.md:1

# Feature: Show the tasks this piece of work needs as they appear

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A task the work itself brings up, such as a question or a build task, shows as soon as it is there [1].

## Context
- Who: the person whose session does the work, at the coding tool in the project [2].
- Depends on: A14.
- Read first: List the usual tasks of a phase.
- Out of scope: sizing a task, which /shape-work does.

## Expectation
- What the person sees and enters: nothing to enter; one task for each thing the work brings up [3].
- When it is refused: nothing is refused.
- What the product keeps: the tasks, in the executor's notes [4].
- What it sends: nothing.
- Rules:
  - DATA.md lists them by phase, under "Found while working", from an interview's questions and the choice between options to a failed check and the changelog lines [3].
  - Build tasks and checkpoints come from the plan and the task list, which are only read [5] [6].
  - Only build tasks have a size, XS, S or M, and L in older plans; every other task shows who it waits on [7].
  - A build task shows what it delivers and where it stands: tests, code, commit [8].
  - Of the hidden eval, the panel shows only whether it was written and whether it passed [9].
- Acceptance criteria:
  - Given a plan of 11 tasks with 4 done, when Code is opened, then it reads "4 of 11 done" and counts what is left by size [10]
  - Given a technical design that waits on three open areas, when Design is opened, then the task that settles them is blocked and names the three [11]
  - Given a review finding that must be fixed, when Code is opened, then the finding is a task [12]
  - Must never: what the hidden eval holds is shown [13]
  - Must never: the panel ticks a task in the task list [14]
- Example: While #14 is built, the panel shows "5 Cancel a visit", M: tests done, code running, commit to come; six more tasks are planned.

## Sources
- [1] document: view-executor-definition-and-design.md:82-83
- [2] document: view-executor-definition-and-design.md:16-18
- [3] document: view-executor-definition-and-design.md:86-94
- [4] document: view-executor-definition-and-design.md:277
- [5] document: view-executor-definition-and-design.md:28
- [6] document: view-executor-definition-and-design.md:245
- [7] document: view-executor-definition-and-design.md:97-98
- [8] document: view-executor-definition-and-design.md:215-216
- [9] document: view-executor-definition-and-design.md:34
- [10] document: view-executor-definition-and-design.md:171-173
- [11] document: view-executor-definition-and-design.md:155-159
- [12] document: view-executor-definition-and-design.md:91
- [13] document: view-executor-definition-and-design.md:363
- [14] document: view-executor-definition-and-design.md:31, 362

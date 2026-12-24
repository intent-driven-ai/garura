# Feature: Show the state of each task as the work runs

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
Each task shows one state that rests on proof, never on an agent saying it is done [1].

## Context
- Who: the person whose session does the work, at the coding tool in the project [2].
- Depends on: A14.
- Read first: the capability's rules.
- Out of scope: a phase's own states.

## Expectation
- What the person sees and enters: the tasks by state, with mark, colour and who each waits on [3].
- When it is refused: nothing is refused.
- What the product keeps: when each task started and ended [4].
- What it sends: nothing.
- Rules:
  - In progress, violet [15]: its agent or script runs, or it is the running command's first unfinished task [5].
  - Done, green: its proof is there, newer than the task before it, its agent ended [6].
  - Planned, sky blue. Will be blocked, hollow sky blue: it waits for a blocked task. Blocked by the person, yellow, also when its tries ran out. Blocked by another issue, coral [15]. Left out, grey: by a setting or the person's answer [7]. Check again, yellow: done, and an earlier phase changed since [14].
  - Whether a step is done comes from the reader that checks a run at its end [8].
  - A question asked only in chat blocks only when the coding tool says it waits [9].
- Acceptance criteria:
  - Given a page that waits for a yes, when the panel shows, then that task is blocked and the command's later tasks will be blocked [10]
  - Given a half-written spec, when its agent still runs, then the task is in progress [11]
  - Given a change in the session or a newer file, when 2 seconds have passed, then the panel shows it [12]
  - Given a done Design task, when the spec changes, then it says "check again" [14]
  - Must never: a half-written page counts as done [1]
  - Must never: the panel records a result for a command [13]
- Example: Three questions wait on Priya; five tasks will be blocked.

## Sources
- [1] document: view-executor-definition-and-design.md:119
- [2] document: view-executor-definition-and-design.md:16-18
- [3] document: view-executor-definition-and-design.md:136-184
- [4] document: view-executor-definition-and-design.md:277
- [5] document: view-executor-definition-and-design.md:106
- [6] document: view-executor-definition-and-design.md:107
- [7] document: view-executor-definition-and-design.md:108-112
- [8] document: view-executor-definition-and-design.md:248-249
- [9] document: view-executor-definition-and-design.md:328-329
- [10] document: view-executor-definition-and-design.md:341-342
- [11] document: view-executor-definition-and-design.md:343
- [12] document: view-executor-definition-and-design.md:252
- [13] document: view-executor-definition-and-design.md:249
- [14] document: view-executor-definition-and-design.md:115
- [15] document: statement-2026-12-24-colours.md:1

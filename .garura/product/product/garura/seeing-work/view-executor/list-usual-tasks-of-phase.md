# Feature: List the usual tasks of a phase

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees the tasks a phase holds before it starts, taken from the steps each command already lists [1].

## Context
- Who: the person whose session does the work, at the coding tool in the project [2].
- Depends on: A14.
- Read first: Show the state of each task.
- Out of scope: tasks that appear only while the work runs.

## Expectation
- What the person sees and enters: nothing to enter; the tasks of the phase, each in a few words, such as "Research" or "Your yes to the model" [3].
- When it is refused: nothing is refused.
- What the product keeps: the tasks, in the executor's notes [4].
- What it sends: nothing.
- Rules:
  - "The phases and their tasks" in DATA.md lists each phase's commands and usual tasks, each step's short name, and the six tasks no command has a step for [5] [6] [16].
  - For a bug, Code holds the steps of /fix-work in place of plan and build [7].
  - The depth of the run decides which usual tasks apply [8].
  - A command's steps are read each time; a step with no short name shows in the command's own words [9].
  - Garura's own housekeeping shows only when it fails [10].
- Acceptance criteria:
  - Given a run at light, when the panel shows, then no task appears that light leaves out [12]
  - Given a command gains a step, when it runs, then the step shows with no change to the panel [13]
  - Given a bug, when Code is opened, then it lists find the cause, your yes, the failing test, the fix, the checks and the commit [7] [14]
  - Must never: a housekeeping step that worked shows [10]
  - Must never: a usual task is added to the command's own task list [15]
- Example: Before /shape-work runs, Priya opens Code on #14 and sees Plan, Build, Review and Merge, with "Split the work into tasks" planned and no build task named yet.

## Sources
- [1] document: view-executor-definition-and-design.md:81
- [2] document: view-executor-definition-and-design.md:16-18
- [3] document: view-executor-definition-and-design.md:136-151
- [4] document: view-executor-definition-and-design.md:277
- [5] document: view-executor-definition-and-design.md:86-94
- [6] document: view-executor-definition-and-design.md:597-608
- [7] document: view-executor-definition-and-design.md:92
- [8] document: view-executor-definition-and-design.md:96
- [9] document: view-executor-definition-and-design.md:99-100
- [10] document: view-executor-definition-and-design.md:594-595
- [12] document: view-executor-definition-and-design.md:340
- [13] document: view-executor-definition-and-design.md:349
- [14] document: view-executor-definition-and-design.md:193-197
- [15] document: view-executor-definition-and-design.md:28
- [16] document: view-executor-definition-and-design.md:610-612

# Increments

Build in thin pieces: make one piece, test it, check it, commit it, then go on. Never write a whole
feature in one pass. Each increment leaves the system working and testable. `build-work` and
`fix-work` follow this rule for every task in `<specs>/todo.md`; `review-work` checks the result.

It applies to any change that touches more than one file, and any time you are about to write more
than about 100 lines before running a test. A one-function change in one file is already an
increment.

## When this applies

Whoever builds or fixes code that touches more than one file, or would write more than about 100 lines before a test runs.

## The cycle, for each increment

1. **Make** the smallest complete piece of the task.
2. **Test** it, test first (`test-first.md`).
3. **Check** it with the project's own commands: the tests, the build, the type check and the lint.
4. **Commit** it, one commit for the increment, with a message that names the issue
   (`commits.md`).
5. **Tick** the task in `<specs>/todo.md` when its last increment lands (command standard, rule 5),
   and go on to the next piece. Carry forward; never restart.

Run each check after a change that could affect it. A second run of the same command on unchanged
code adds nothing.

## How to slice

- **Vertical first.** One complete path through the stack per increment: "create a booking" (store,
  interface, screen) before "list bookings". Each increment does something a person or a test can
  see end to end.
- **Contract first, when two sides are built apart.** Increment 0 commits the interface
  (`knowledge/architecture/interface-contracts.md`); then each side is built against it; then they
  are joined and tested together.
- **Riskiest first.** When one piece is uncertain (a live connection, an outside provider, a hard
  limit), prove it first. If it fails, you learn before building on it.

## The rules

### 0. Simplest thing first

Before writing, ask what the simplest thing is that could work. After writing, ask:

- Could this be fewer lines?
- Does each abstraction earn its cost?
- Am I building for this task, or for a future no one asked for?

| Too much | Enough |
|----------|--------|
| a generic event bus with middleware, for one notification | a function call |
| an abstract factory, for two similar components | two plain components with a shared helper |
| a form builder driven by configuration, for three forms | three forms |

Three similar lines are better than an abstraction made too early. Write the plain, clearly correct
version first; make it fast only once tests prove it correct.

### 0.5. Stay inside the task — SEEN, LEFT ALONE

Touch only what the task needs. Do not tidy code next to the change, re-order imports in files you
are not changing, remove comments you do not fully understand, add a feature because it seems
useful, or modernise syntax in files you only read.

When you see something worth fixing outside the task, write it down and leave it:

```
SEEN, LEFT ALONE:
- the date formatter has an unused import (not part of this task)
- the sign-in errors could say more (a separate task)
```

The list goes into the run record under what was left open (command standard, rule 9), so a person
can decide whether it becomes an issue. The command never fixes it in the same change.

### 1. One thing at a time

An increment holds one logical change and nothing else. A new component, a refactor of an old one, and a build
setting change are three increments and three commits, never one.

### 2. Always compiles

After every increment the project builds and the existing tests pass. Never leave the code broken
between increments.

### 3. Hide what is not ready

When an unfinished feature must be merged in pieces, put it behind a flag that is off by default,
so no person sees it until it is complete.

### 4. Safe defaults

New code starts with the careful choice: off rather than on, private rather than shared, refuse
rather than guess.

### 5. Each increment can be reverted on its own

- Adding (a new file, a new function) is easy to revert; keep changes to existing code small.
- A schema change ships with its way back.
- Never delete something and add its replacement in the same commit; split them.

## Red flags

- More than about 100 lines written without running a test.
- Two unrelated changes in one increment.
- "Let me just add this too."
- The test or check step skipped to go faster.
- The build or tests broken between increments.
- A large pile of uncommitted changes.
- An abstraction built before its third use.
- Files outside the task touched "while I am here".
- A new helper file for a one-time operation.

## Done means

- Each increment was tested and committed on its own.
- The full suite passes and the build is clean, with the project's own commands.
- The task works end to end as its feature page says.
- No uncommitted changes remain, and `<specs>/todo.md` is ticked.

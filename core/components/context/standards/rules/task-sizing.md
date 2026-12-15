# Task Sizing

How `shape-work` cuts the work of one issue into tasks, and how big each task may be. Every task
must be small enough to make, test and check in one focused session. `shape-work` writes the plan to
`<specs>/plan.md` and the task list to `<specs>/todo.md` on the issue's branch (command standard,
rule 5); `build-work` and `fix-work` tick tasks as they finish them.

## When this applies

When the work of one issue is cut into tasks for a builder: how big a task may be, when to split or join
tasks, and in which order they come.

Plan before any code: read the feature pages, the technical design and the code; find the patterns
the code already uses; map what depends on what; note the risks and the unknowns. Planning writes
no code.

## Sizes

| Size | Files | Scope | Example |
|------|-------|-------|---------|
| XS | 1 | one function or one setting | a new input check |
| S | 1–2 | one component or one endpoint | a new endpoint |
| M | 3–5 | one feature path | a sign-up flow |
| L | 5–8 | a feature across several parts | search with filters and pages |
| XL | 8+ | too large: split it | — |

An agent does best on S and M tasks. Prefer S and M. Split an L where you can, and always split
an XL.

**Aim for about one task per feature.** A feature that is too big for an M is split; a feature
that is small is one task, not several. Join XS tasks that touch the same files into one task: two
tasks that edit the same file cost two rounds of checks and gain nothing. A plan with more than
twice as many tasks as features is cut too fine; `shape-work`'s check warns about it, and about
two XS tasks that share files ("join them"). The task that sets up tools is not counted.

## When to split

Split a task when any one of these holds:

- it cannot be done inside a single focused session (about two hours of agent work);
- its title has "and" in it: that is two tasks;
- it needs more than three acceptance criteria;
- it touches two or more parts that do not depend on each other (for example sign-in and billing).

## Order

1. **Slice vertically.** Each task delivers one complete path a person or a test can see ("a
   patient can book a visit": store, interface and screen), not one layer of the whole system ("all
   the tables", then "all the endpoints").
2. **Follow the dependencies.** Build what others depend on first: the data shape, then the
   interface (`knowledge/architecture/interface-contracts.md`), then what calls it.
3. **Riskiest first.** Put the most uncertain task early, so a failure is found before other work
   rests on it.
4. **Each task leaves the system working.** No task ends with a broken build (`increments.md`).
5. **A checkpoint after every three tasks.** The tests pass, the build is clean, the main flow works end to
   end. A checkpoint can also be a stop for a person, by its setting (command standard, rule 7).

Independent paths, tests for finished work and documentation can run in parallel. Schema changes,
shared state and chains of dependent tasks run in order. Work that shares an interface waits for the
interface to be committed first.

## Never overwrite an open plan

Look first at `<specs>/plan.md` and `<specs>/todo.md`: do they exist, and do they still hold unticked tasks? Do this before you write either file.

- **The same work is being re-planned** (the person asked to revise or extend it): edit the existing files where they are.
- **Different work:** do not go on; ask. The unticked tasks may be in progress in another session. Never
  delete, overwrite or rename the files yourself; show the conflict and let the person choose: finish
  the old plan, drop it on purpose, or put the new one elsewhere.

## The task template

Each task is one block in `<specs>/plan.md`:

```markdown
## Task <n>: <short title, no "and">

**Delivers:** <one paragraph: what this task achieves, for which feature page>
**Covers:** <feature-id>/criterion-<n>, <feature-id>/never-<n>   (or "setup")
**Files likely touched:** <paths>
**Check:**
- [ ] Tests pass: <the project's focused test command>
- [ ] Build succeeds: <the project's build command>
- [ ] By hand: <what a person would look at, if anything>
**Depends on:** <task numbers, or "none">
**Size:** <XS | S | M | L>
**Risk:** <high | medium | low>: <why>
```

The acceptance criteria are the feature-page lines the Covers ids name. The commands are the
project's own, found as `test-first.md` says, never assumed.

## The plan file and the task list

`<specs>/plan.md` starts with `Source spec: <product>` and `Issue: #<n>`, then holds the feature
pages it serves, a one-paragraph overview, the technical decisions it rests on (each pointing to
its ADR or design), the task blocks and the checkpoint blocks (`## Checkpoint: <name>`) in build
order, the risks with their impact and what reduces them, and the open questions for a person.

`<specs>/todo.md` is the checklist only: one line per task and per checkpoint, in the same order,
`- [ ] Task <n>: <title>` and `- [ ] Checkpoint: <name>`, ticked `- [x]` as the work finishes. A
line with no task number is a note; nothing builds it.

## Red flags

- Building starts with no written task list.
- An open plan for different work was overwritten without asking.
- A task says "build the feature" and covers no criterion.
- A task with no check step.
- Every task is L or XL.
- No checkpoints between tasks, or one after every task or two.
- More than twice as many tasks as features, or XS tasks that share files.
- The order ignores what depends on what.

## Before building starts

- [ ] Every task covers its criteria and has a check step.
- [ ] The dependencies are found and the order follows them; the riskiest task is early.
- [ ] No task touches more than about five files.
- [ ] A checkpoint sits after every three tasks.
- [ ] About one task per feature; XS tasks on the same files are joined.
- [ ] No open plan was overwritten without the person's word.
- [ ] The person approved the plan, or the stop was turned off and the skip was recorded.

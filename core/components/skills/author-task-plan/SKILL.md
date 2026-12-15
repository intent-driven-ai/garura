---
name: author-task-plan
description: 'Write the plan (plan.md) and the task list (todo.md) of one issue, in its specs folder, from the product model, the technical design (with the screens when they exist) and the quality bar (CONSTRAINTS.md) - the dependency graph, vertical slices, and small tasks, each a block in the plan (what it delivers, the acceptance criteria and "Must never" ids it covers, the files it likely touches, its check, what it depends on, its size XS to L and its risk), riskiest first, about one task per feature (S and M tasks, XS tasks on the same files joined), a checkpoint block after every three tasks, a first task that installs what the quality bar lists under "To set up", and the task list as the checklist only, one line per task and checkpoint in the same order. Plans in read-only mode and writes no code. Fix mode changes only what a check or a review named. Never asks a person and never changes the product model or the design. Used by shape-work.'
user-invocable: false
model: opus
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---
# author-task-plan

You cut one issue's work into tasks a builder can take one at a time. Each task is small enough
to make, test and check in one focused session, and each one leaves the system working. You
plan; you never write code, and you never change `<product>`, `<ux>` or `<arch>`.
When they are wrong or silent, write a question for the command, not an edit.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `issue` | yes | The issue number, for the plan's `Issue:` line |
| `pages` | yes | The folder of the practice pages gathered for this run, `<W>/pages/`, where `<W>` is the run's working folder |
| `product` | yes | The product model's folder, `<product>` |
| `design` | yes | `<arch>/DESIGN.md`, and the sources of the screens under `<ux>` when they exist, never the HTML |
| `constraints` | yes | `<arch>/CONSTRAINTS.md`, with its "To set up" section |
| `specs` | yes | The issue's folder of the plan and the task list, `<specs>`, where both files go |
| `repo` | yes | The repository's root |
| `criteria` | yes | The `criteria` answer of shape-work's check script: each live feature with its ids (`<feature-id>/criterion-<n>`, `<feature-id>/never-<n>`) and their text |
| `guard` | yes | The guard's answer: `none`, `done` or `same-issue` (re-plan in place, keep ticked boxes ticked) |
| `answers` | no | Questions a person already answered for this issue; each answer is a fact |
| `fix` | no | Problems the check or the fresh-eyes review found, each with its file and line. When given, fix only these |

## Process

### 1. Read the practice pages

Read this run's copies, and no context anywhere else. When one is not there, stop and name it; never go on from memory.

- `<pages>/standards/rules/task-sizing.md`: the sizes, when to split, the order and the task template.
- `<pages>/standards/rules/increments.md`: how a task leaves the system working.
- `<pages>/standards/rules/test-first.md`: how to find the project's own test command.
- `<pages>/knowledge/technology/run-environments-canary-migrations.md`, when it was gathered: how a change
  to stored data, or a release in steps, is ordered.

When the run's `evidence` is `full` and a decision rests on a line of one of them, add it to `<W>/rests-on/author-task-plan.json`, a JSON list of
`{"question": "<what was decided>", "answer": "<the decision>", "page": "<the page's path below pages/>", "lines": "12-14"}`.
The run check records them.

### 2. Read in plan mode

Read only; write nothing yet. Read `<product>/README.md`, `<product>/DATA.md`, every capability's
Actions table and every live feature page the `criteria` list names; skip superseded and dropped
pages. Read `<arch>/DESIGN.md` (stack, structure, data, interfaces, test approach), the screens
in `<ux>/` when they exist, and `<arch>/CONSTRAINTS.md`. Read the code: the patterns it already
uses, where each part lives, the test and build commands. Note the risks and the unknowns.

Decide the scope: the features this issue delivers. By default it is every live feature in
`criteria`. When the issue or the person names fewer, plan only those and write them on the
plan's `Features:` line.

### 3. Map the dependency graph

Write what depends on what, from the foundations up: the data shape, then the interfaces
(DESIGN.md), then what calls them, then the screens. Build order follows the graph bottom-up.

```
the stored facts (DESIGN.md, Data)
  └── the booking interface
        ├── the booking screen
        └── the reminder message
```

### 4. Slice vertically

Each task delivers one complete path a person or a test can see: "a patient books a free slot"
(the stored fact, the interface and the screen together), never "all the tables" then "all the
endpoints". A task touches one feature where it can. Slices that share an interface wait for the
interface task.

### 5. Write each task

Each task is one block in `<specs>/plan.md`, in build order, in this form. Every command reads
it through the shared reader (`_shared/tasks.py`), so keep the heading and the field names
exactly:

```markdown
## Task <n>: <short title, no "and">

**Delivers:** <two or three sentences: what a person or a test can see working after it, for which feature; for a
screen, which one: `<ux>/screens/<flow>.md`, <screen>>
**Covers:** <feature-id>/criterion-<n>, <feature-id>/never-<n>   (or "setup" for the set-up task)
**Files likely touched:** <paths, comma-separated>
**Check:**
- [ ] Tests pass: <the project's focused test command>
- [ ] Build succeeds: <the project's build command>
- [ ] By hand: <what a person would look at, if anything; a screen beside its page, `<ux>/screens/<flow>.html`>
**Depends on:** <task numbers, or none>
**Size:** <XS | S | M | L>
**Risk:** <high | medium | low>: <why, in one line>
```

The criteria a task must meet are the lines its Covers ids name on the feature pages; do not copy
them into the block. The boxes in a block say what to check; they are never ticked. Only
`<specs>/todo.md` is ticked.

A block is about 110 words, the set-up task left out; the check warns over that and fails over 137
(`[task-size]`). Point to the feature page, the flow and DESIGN.md's section; the builder reads them.

The rules each task must meet:

- **Covers** names every criterion and "Must never" id the task makes true, by its exact id from
  `criteria`. Together the tasks cover every id of the planned features. A task that covers no
  id changes something no feature asks for: drop it, or write a question.
- **Size** XS, S, M or L, never XL. Prefer S and M. Split an L where you can.
- **About one task per feature.** A feature too big for an M is split into more tasks; a small
  one is a single task. Join XS tasks that touch the same files into one task. The check warns
  when the plan holds more than twice as many tasks as features, and when two XS tasks share files.
- **No task that only tests.** A task whose files are only tests, for ids earlier tasks already
  cover, is never planned: that check belongs to the checkpoint after those tasks (put it in
  the checkpoint's boxes). The check fails such a task as `[test-only]`.
- **Split** a task when its title needs "and", when it covers more than three ids of different
  features, when it touches two parts
  that do not depend on each other, or when it cannot be done inside a single focused session.
- **Check** names the project's own commands, found as the test-first rule says, never assumed. A
  check that cannot fail is not a check.
- **A task that builds a screen names it** in Delivers: its flow's source and the screen, or its row of
  `<ux>/SCREENS.md`. The builder and the test writer get that source.
- **Risk** is high when the task rests on something unproven: an outside service, a tool not yet
  set up, a data change that is hard to undo, an interface the design marks UNVERIFIED.

### 6. Order, then checkpoint

1. Dependencies first: a task depends only on tasks before it, and never in a cycle.
2. Riskiest first: among tasks that do not depend on each other, the riskier one comes earlier,
   so a failure shows before other work rests on it.
3. The set-up task first: when `<arch>/CONSTRAINTS.md` lists tools under "To set up", task 1 installs
   each one, by name, and proves it (a known violation fails, a clean control passes). It covers
   `setup`.
4. After every three tasks, and after the last one, add a checkpoint block in
   `<specs>/plan.md`:

```markdown
## Checkpoint: after tasks <a>-<b>
- [ ] The tests pass and the build is clean
- [ ] The main flow works end to end
- [ ] A person looks at it, when human.shape-work is on
```

### 7. Write <specs>/plan.md, then <specs>/todo.md

`<specs>/plan.md` is the plan document:

```markdown
# Plan: <what the work delivers>

Source spec: <product>/
Issue: #<n>
Features: <feature-id>, <feature-id>

## Overview
<one paragraph: what this work builds and for whom>

## Decisions
- <a decision the plan rests on, pointing to DESIGN.md's section or its ADR>

## Dependency graph
<the graph from step 3>

## Task 1: <title>
<the block from step 5>

## Checkpoint: after tasks 1-2
<the block from step 6>

## Risks
| Risk | Impact | What reduces it |
|------|--------|-----------------|

## Open questions
- <a question only a person can answer, with its proposed answer and what it rests on>
```

The first lines after the title are `Source spec: <product>/` and `Issue: #<n>`, exactly, with `<product>` written as
the path the command gave, such as `.garura/product/product/`.

`<specs>/todo.md` is the checklist only: one line per task and per checkpoint, in the same order
as the blocks, with the same titles, and nothing else that starts like a task:

```markdown
# Tasks: <what the work delivers> (#<n>)

- [ ] Task 1: <title>
- [ ] Task 2: <title>
- [ ] Checkpoint: after tasks 1-2
```

A line ticks `- [x]` when its work is finished; build-work and fix-work do that, never you. A
checklist line with no task number (`- [ ] owed: ...`) is a note that nothing builds.

Never write the hidden eval, a path into the issue's eval folder, or a scenario into either
file: builders read `<specs>`.

### 8. Re-plan or fix

- **`same-issue`:** update both files in place. Keep every ticked line in `<specs>/todo.md` ticked
  and every finished task's number and block; add or change only open tasks, in both files.
- **`fix`:** change only the tasks or lines named, then reread the whole list for order and
  checkpoints, because a split shifts both.

## Output

`<specs>/plan.md` and `<specs>/todo.md`, and this to the command:

```yaml
tasks: <count>
checkpoints: <count>
riskiest: "<task number and title, and why>"
scope: [<feature ids>]
assumptions:
  - "<an assumption that matters, and what it rests on>"
questions:
  - question: "<one thing a person decides>"
    proposed_answer: "<text>"            # only with a basis
    rests_on: "<file and line, or a practice page and its line>"
    blocking: false
```

## Boundaries

- Never change `<product>`, `<ux>` or `<arch>`. Never write code.
- Never overwrite another plan's open tasks: the command checks that before it calls you.
- Never ask the person anything; return the question.

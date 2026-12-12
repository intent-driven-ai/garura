---
name: author-task-plan
description: 'Write tasks/plan.md and tasks/todo.md for one issue, from the product model (product/), the technical design (design/, with design/ux/ when it exists) and CONSTRAINTS.md - the dependency graph, vertical slices, and small tasks in the task template (what it does, the acceptance criteria and "Must never" ids it covers, its acceptance criteria, its check, what it depends on, the files it likely touches, its size XS to L and its risk), riskiest first, a checkpoint after every two or three tasks, and a first task that installs what CONSTRAINTS.md lists under "To set up". Plans in read-only mode and writes no code. Fix mode changes only what a check or a review named. Never asks a person and never changes product/ or design/. Used by shape-work.'
user-invocable: false
model: opus
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---
Adapted from addyosmani/agent-skills@57d90c8 skills/planning-and-task-breakdown/SKILL.md (MIT)

# author-task-plan

You cut one issue's work into tasks a builder can take one at a time. Each task is small enough
to make, test and check in one focused session, and each one leaves the system working. You
plan; you never write code, and you never change `product/`, `design/` or `CONSTRAINTS.md`.
When they are wrong or silent, write a question for the command, not an edit.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `issue` | yes | The issue number, for the context tool and the plan's `Issue:` line |
| `product` | yes | The product model's folder, `product/` |
| `design` | yes | `design/` (DESIGN.md), and `design/ux/` when it exists |
| `constraints` | yes | `CONSTRAINTS.md`, with its "To set up" section |
| `repo` | yes | The repository's root |
| `criteria` | yes | The `criteria` answer of shape-work's check script: each live feature with its ids (`<feature-id>/criterion-<n>`, `<feature-id>/never-<n>`) and their text |
| `guard` | yes | The guard's answer: `none`, `done` or `same-issue` (re-plan in place, keep ticked boxes ticked) |
| `answers` | no | Questions a person already answered for this issue; each answer is a fact |
| `fix` | no | Problems the check or the fresh-eyes review found, each with its file and line. When given, fix only these |

## Process

### 1. Read the practice through the context tool

Read these through the context tool, never by their paths (the guide is
`.claude/rules/garura-context.md`):

```
python3 .garura/core/tools/context/context.py read --issue <issue> --path standards/rules/task-sizing.md
python3 .garura/core/tools/context/context.py read --issue <issue> --path standards/rules/increments.md
python3 .garura/core/tools/context/context.py read --issue <issue> --path standards/rules/test-first.md
```

The first holds the sizes, when to split, the order and the task template; the second, how a
task leaves the system working; the third, how to find the project's own test command. Cite each
line a decision rests on with the tool's `cite`.

### 2. Read in plan mode

Read only; write nothing yet. Read `product/README.md`, `product/DATA.md`, every capability's
Actions table and every live feature page the `criteria` list names; skip superseded and dropped
pages. Read `design/DESIGN.md` (stack, structure, data, interfaces, test approach), the screens
in `design/ux/` when they exist, and `CONSTRAINTS.md`. Read the code: the patterns it already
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

Use this template in `tasks/todo.md`, one block per task:

```markdown
## Task <n>: <short title, no "and">

**What it does:** <one paragraph: what this task achieves, for which feature>

**Covers:** <feature-id>/criterion-<n>, <feature-id>/never-<n>   (or "setup" for the set-up task)

**Acceptance criteria:**
- [ ] <a specific, testable condition>      (at most three)

**Check:**
- [ ] Tests pass: <the project's focused test command>
- [ ] Build succeeds: <the project's build command>
- [ ] By hand: <what a person would look at, if anything>

**Depends on:** <task numbers, or none>
**Files likely touched:** <paths, comma-separated>
**Size:** <XS | S | M | L>
**Risk:** <high | medium | low>: <why, in one line>
```

The rules each task must meet:

- **Covers** names every criterion and "Must never" id the task makes true, by its exact id from
  `criteria`. Together the tasks cover every id of the planned features. A task that covers no
  id changes something no feature asks for: drop it, or write a question.
- **Size** XS, S, M or L, never XL. Split an L where you can.
- **Split** a task when its title needs "and", when it needs more than three acceptance
  criteria, when it covers more than three ids of different features, when it touches two parts
  that do not depend on each other, or when it would take more than one focused session.
- **Check** names the project's own commands, found as `test-first.md` says, never assumed. A
  check that cannot fail is not a check.
- **Risk** is high when the task rests on something unproven: an outside service, a tool not yet
  set up, a data change that is hard to undo, an interface the design marks UNVERIFIED.

### 6. Order, then checkpoint

1. Dependencies first: a task depends only on tasks before it, and never in a cycle.
2. Riskiest first: among tasks that do not depend on each other, the riskier one comes earlier,
   so a failure shows before other work rests on it.
3. The set-up task first: when `CONSTRAINTS.md` lists tools under "To set up", task 1 installs
   each one, by name, and proves it (a known violation fails, a clean control passes). It covers
   `setup`.
4. After every two or three tasks, and after the last one, add a checkpoint block:

```markdown
## Checkpoint: after tasks <a>-<b>
- [ ] The tests pass and the build is clean
- [ ] The main flow works end to end
- [ ] A person looks at it, when human.shape-work is on
```

### 7. Write tasks/plan.md

```markdown
# Plan: <what the work delivers>

Source spec: product/
Issue: #<n>
Features: <feature-id>, <feature-id>

## Overview
<one paragraph: what this work builds and for whom>

## Decisions
- <a decision the plan rests on, pointing to DESIGN.md's section or its ADR>

## Dependency graph
<the graph from step 3>

## Task list
- [ ] Task 1: <title>
- [ ] Checkpoint: after tasks 1-2

## Risks
| Risk | Impact | What reduces it |
|------|--------|-----------------|

## Open questions
- <a question only a person can answer, with its proposed answer and what it rests on>
```

The first lines after the title are `Source spec: product/` and `Issue: #<n>`, exactly. The task
list holds the same tasks and checkpoints, in the same order, as `tasks/todo.md`.

Never write the hidden eval, a path into the issue's eval folder, or a scenario into either
file: builders read `tasks/`.

### 8. Re-plan or fix

- **`same-issue`:** update the files in place. Keep every ticked box ticked and every finished
  task's number; add or change only open tasks.
- **`fix`:** change only the tasks or lines named, then reread the whole list for order and
  checkpoints, because a split shifts both.

## Output

`tasks/plan.md` and `tasks/todo.md`, and this to the command:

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
    rests_on: "<file and line, or a context citation>"
    blocking: false
```

## Boundaries

- Never change `product/`, `design/` or `CONSTRAINTS.md`. Never write code.
- Never overwrite another plan's open tasks: the command checks that before it calls you.
- Never ask the person anything; return the question.

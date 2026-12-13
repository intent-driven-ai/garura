# Concurrent Read-Only Fan-Out

A command runs its steps one at a time. This rule names the one exception: a single step may run
several independent sub-tasks at once, then wait for all of them before the next step reads their
results. The work and its result are the same; only the time drops. The common case is
`review-work` and `validate-work`, which start several reviewers or lenses at once.

Parallel building, where sub-tasks may change the same files and need separate worktrees, is not
covered here.

## When a fan-out is allowed

A batch of sub-tasks (sub-agents, or subprocesses inside one script) may run at once only when all
three hold:

1. **Read-only over shared inputs.** Each sub-task only reads what they share (the change, the
   code, the product model). None changes the working tree.
2. **Distinct output paths.** Each sub-task writes only to its own output file. No two write the
   same file, so no lock is needed.
3. **No sibling dependency.** No sub-task reads another's output. If one needs another's result,
   they run one after the other.

If any condition fails, the step stays serial. The conditions are a checklist the step states,
not a judgment made at run time.

## The bounded join

A fan-out is always bounded and joined:

- **Bounded** — the set of sub-tasks is fixed when the step starts (every lens the command runs,
  every file in a list). No sub-task starts more sub-tasks.
- **Joined** — the step waits for every sub-task before anything reads their results. No later
  step sees a partial set.
- **Order-stable** — results are collected in the batch's input order, so the outcome is the same
  whether the sub-tasks ran at once or one by one.

## Isolation still holds

Running at once never relaxes what each sub-task may see. Each reviewer receives only what its
"Never receives" list allows, and no reviewer sees another's findings until the command collects
them (command standard, rule 3; `builder-isolation.md`).

## The two forms

- **Sub-agents** — the command starts N independent read-only agents in one batch (one message,
  N calls), waits for all, then goes on. Example: the security, performance, accessibility and
  test lenses of a review, each writing only its own findings file.
- **Inside a script** — one script runs its independent subprocesses through a bounded worker
  pool and collects the results in input order. Example: a check script that runs each linter on
  its own and writes one result per linter.

## Saying it in a command

A step that fans out says so in one line, and names the three conditions: for example, "start one
reviewer per lens at once (read-only fan-out: each reads only the change, writes only its own
findings, none reads another's — wait for all before collecting)".

## Related

- `builder-isolation.md` — what each agent is given.
- `resolution.md` — each reviewer's findings name what they rest on.

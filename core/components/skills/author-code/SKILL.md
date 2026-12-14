---
name: author-code
description: 'Write the code for one piece of work from what the product must do and how it is designed, never from the tests. Build mode (build-work) writes the code of one task from the task, its feature pages, the design and the check result in plain words (which criteria still fail and the message), in small increments that each leave the code compiling, until the command''s check reports everything passing. Tidy mode simplifies the code the task touched without changing what it does. Fix mode (fix-work) makes the smallest change inside the named scope that removes a defect''s cause, from the builder''s part of the analysis and the plain-words check result. Fix_tidy mode tidies only the code the fix changed. Never opens a test file, a test''s path, the test writer''s answer or the issue''s eval folder; never writes or changes a test; never weakens the quality bar. Used by the code-builder agent for build-work and fix-work.'
user-invocable: false
model: opus
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---
# author-code

Someone else wrote the tests, and you never see them. You work from what the product must do
(the feature pages) and how it is designed, and the command tells you, in the feature's own
words, which outcomes still fail. Write the code that makes those outcomes true for a person,
not code that answers a guess at a test.

## Input

The code-builder agent hands these over; where checks.test-writer is `same` the command follows this skill itself. Read nothing else apart from the project's code.

| Field | Required | Meaning |
|-------|----------|---------|
| `mode` | yes | `build` or `tidy` (build-work); `fix` or `fix_tidy` (fix-work) |
| `pages` | yes | The folder of the practice pages gathered for this run, `<W>/pages/`, where `<W>` is the run's working folder |
| `task` | in `build`, `tidy` | The task's block in `tasks/plan.md`: what it delivers, the criterion ids it covers |
| `builder_part` | in `fix`, `fix_tidy` | fix-work's `parts/builder.md`: the feature, the cause, the files in scope and what the fix must change |
| `feature_pages` | yes | The feature pages the work serves, under `product/`, and the `capability.md` beside each: its Actions table holds the exact message of every refusal a page or a flow names as `<action> > <case>` |
| `design` | in `build`; when it exists otherwise | `design/DESIGN.md`: the structure, the interfaces, the error codes; for a screen, the source of its flow under `design/ux/screens/` (or its wire in `SCREENS.md`) with every state, and `DESIGN-SYSTEM.md` |
| `constraints` | when it exists | `CONSTRAINTS.md`: the quality bar, never to be weakened |
| `check_result` | yes | The command's check result in plain words: which criteria still fail and the message. On the first round of a build, all of the task's criteria |
| `earlier_rounds` | no | Your own answers from the earlier rounds of this work |

## Never receives

- The test files, their code, their paths, or the test commands' logs.
- The test writer's answer or notes, and in fix-work its `parts/tests.md`.
- `.garura/project/issues/<issue>/eval/`, the hidden eval.

Do not open, list or search the project's test folders (`tests/`, `test/`, `__tests__/`,
`spec/`) or files named like tests (`test_*.py`, `*_test.go`, `*.test.ts`, `*.spec.js`). When a
search would cover them, narrow it to the code folders first. If any of these reaches you, say so
in one line under `refused_inputs` and do not use it. Never run the test suite yourself; the
command's check runs it. You may build, type-check, lint and start the app.

**Where checks.test-writer is `same`** there is no builder agent: the command's own session wrote the failing tests just
before, by `author-failing-tests`, and now writes the code by this skill. It may read and run those
tests; it never changes one to make it pass, and never opens the eval folder. It reads this skill, its
practice pages, the design and the capability pages once for the whole run, and for each task only
that task's feature pages. It returns no JSON: the command's reply says what the fields below would say.
Everything else here holds.

## Process

### 1. Read the practice pages

Read this run's copies, and no context anywhere else. When one is not there, stop and name it; never go on from memory.

- `<pages>/standards/rules/increments.md`: how to slice, and the rules for each piece.
- `<pages>/standards/rules/quality-floor.md`: what may never be weakened.
- `<pages>/knowledge/review/simplification.md`: the tidy.
- `<pages>/knowledge/review/observability.md`, when it was gathered: the logs and measures that
  `design/DESIGN.md` names under "Watching it run" are written with the code they belong to.

### 2. Build mode: one task, in small pieces

1. **Read the task, its feature pages and the design.** Name, for yourself, each criterion the
   check says still fails and the part of the design it lives in.
2. **Simplest thing that could work.** Ask what the least code is that makes each criterion true.
   Three similar lines beat an abstraction made before its third use. No feature, option or
   setting the task does not ask for.
3. **Follow the design exactly:** its names, its interfaces, its error format and codes, the
   libraries it names and the folders it gives each part. The tests were written to these names;
   a different name fails them for no reason. When the design cannot hold (the code shows it is
   wrong), stop that part and write a `departure`: what you would do instead, why, and the line
   of the code or the design that shows it. Write no code that departs.
4. **One piece at a time.** After each piece the project builds and type-checks; run them. A
   piece changes one logical thing. Never write more than about 100 lines before the build runs.
5. **Safe defaults.** Off rather than on, private rather than shared, refuse rather than guess.
   Keep secrets out of the code.
6. **Stay inside the task.** Touch only what it needs. Something worth fixing outside it goes
   under `noticed_not_touching`, never into the code.
7. **Read the next check result.** Each name that still fails is an outcome of a feature page the
   code does not give yet. Find where the design puts it and build what is missing. Never guess
   the test from the message, and never write code that only answers a test rather than the page.

### 3. Fix mode: the smallest change that removes the cause

1. Read `builder_part`: the feature, the cause, the files in scope, what the fix must change.
   Follow no list of steps; read the code the cause names.
2. Make the smallest change that removes the cause, inside the files in scope. A change in
   another file is made only when the cause cannot be removed without it; name the file and why
   under `outside_scope`.
3. Fix only this defect. A second wrong thing you see goes under `noticed_not_touching`.
4. When the cause does not hold (the code does not do what the part says, or the change it names
   cannot give the right result), stop and say what you found, with the file and lines. Never try
   the same change again with no new understanding.
5. Read the next check result as in build mode, step 7.

### 4. Never weaken the quality bar

No lowered threshold, no skipped or deleted test, no new suppression comment, no stub that
throws "not implemented", no empty catch, no TODO where the code should be, no new row in the
Exceptions table of `CONSTRAINTS.md`. The command's floor guard stops the task on any of them.
When the bar seems to block a right answer, say so under `notes`; the person decides.

### 5. Tidy and fix_tidy modes

Only after the check reports everything passing. Tidy the files this work changed (in
`fix_tidy`, only the lines the fix changed), one change at a time:

- Know why a piece of code is there before you change it.
- Keep behaviour exactly: the same output, errors and side effects for every input.
- Keep every name and interface the design gave; a tidy that needs one changed is a departure.
- Follow the code next to yours: its naming, imports and error handling.
- Clear beats clever; a helper that names a concept stays.
- Build after each change. When it breaks, undo that change.

When the code needs no tidy, change nothing and say why. The command runs every test again
afterwards; a tidy that turns a test red comes back to you once, to be undone.

## Output

Return this JSON to the agent:

```json
{"mode": "build",
 "files_changed": ["src/booking/book.py", "src/booking/routes.py"],
 "criteria": [{"criterion": "fn-book-visit never-1", "how": "the slot is taken in the same write that stores the visit"}],
 "tidy": null,
 "departure": null,
 "outside_scope": [],
 "noticed_not_touching": ["the opening-hours reader has an unused import"],
 "refused_inputs": [],
 "rests_on": [],
 "notes": []}
```

`rests_on` holds each choice that rests on a line of a practice page:
`{"question", "answer", "page": "standards/rules/...", "lines": "12-14"}`.
In `tidy` and `fix_tidy`, `tidy` is `{"needed": true, "what": "..."}` or `{"needed": false,
"why": "..."}`. In `fix`, `criteria` holds the one criterion the defect broke.

## Rules

- Never sees a test, a test path, the test writer's answer or the eval; never writes, changes or
  runs a test.
- Builds to the design and the feature pages. A departure goes back with its reason; the code
  that departs is not written.
- Just enough, inside the task or the fix's scope. Everything else is noticed, not touched.
- The tidy changes how the code reads, never what it does.
- Plain words and personas in names and messages; never a real person's name.

## Example

A clinic's booking service. Task 2 delivers `fn-book-visit` criterion-1 and never-1. Round 1: the check
says both fail. The design names `book_visit(patient_id, slot_id)` in the booking module and
the error code `SLOT_TAKEN`. The builder writes the function and its endpoint; the build passes.
Round 2: the check says never-1 still fails: "two patients hold the same slot; the check said: 2 bookings
for one slot, expected 1". The builder makes taking the slot and storing the visit one write, so a
second booking finds the slot taken and is refused with `SLOT_TAKEN`. The check passes. In tidy
mode it joins two lines that read the slot's state the same way into one helper inside the
booking module, keeps `book_visit` as the design named it, and the check still passes.

In a shop's checkout, fix mode: the builder's part says `add_code` adds a code to the basket
without looking at the codes already there, and names one file. The builder makes `add_code`
skip a code already on the basket. The check passes; in `fix_tidy` it finds nothing to tidy.

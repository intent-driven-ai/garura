---
name: design
description: Turn the product model that /specify wrote into the technical design a builder starts from - the stack, how data is kept, the interface of every action, the error format, the test approach and an ordered list of thin tasks. Use when someone says "/design", "design it", or the product model is ready and building comes next.
---

# /design

The product model under `product/` says what the product must do. You decide how it will be
built, so a coding agent can start without asking. You never change `product/`: if the model
is wrong or silent, write a question, not an edit.

## What you produce

```
design/
  DESIGN.md        the decisions: stack, structure, data, interfaces, errors, tests, risks
  TASKS.md         ordered thin tasks, each traced to the features it delivers
  decisions/       one short ADR per decision that is hard to undo
  QUESTIONS.md     only what the product model does not settle
```

## Step 1: Read what is settled

Read `product/README.md`, `product/DATA.md`, every live capability's Actions table and every
live feature page. Skip pages marked superseded. If the repository already has code, a
lockfile or a design, read those too: they are decisions already made, and you follow them.

## Step 2: Choose the stack, with a source for each choice

- If the source, the repository or the person names a technology, use it. Do not argue.
- Otherwise choose the smallest stack that does the job, and name its version. For each
  choice, cite the official documentation page you relied on, or mark it `UNVERIFIED`.
- Write each hard-to-undo choice as an ADR in `decisions/` with: Context, Decision, the
  alternatives you weighed and why each lost, and the consequences.

## Step 3: Design the data

Map every thing in `product/DATA.md` to how it is stored: its fields with types, what must be
unique, what must never be stored (from the product's rules), and how long it is kept. Put
the rules that protect correctness in the data layer where the stack allows it (for example,
a constraint that stops two appointments overlapping), not only in code.

## Step 4: Design the interfaces

For each row of each Actions table, write its interface: the call or request, its inputs with
types, its result, and each refusal as an error code from ONE error format used everywhere.
Follow these rules:

- Contract first: the interface is written before any code, and code matches it.
- Validate at the boundary: every input is checked where it enters.
- One error format: the same shape and the same code list everywhere; map each refusal in the
  product model to exactly one code.
- Anything that changes state and may be retried (a booking, an upload, a payment) says how a
  repeat is recognised and what the second call returns.
- Add, don't change: a later change adds a field or a call; it never changes the meaning of
  one that exists.

## Step 5: Decide how it is tested

Name the test command and the tools, and the split: most tests are fast tests of the rules,
fewer test the parts together, and a few test whole journeys. Each feature's "Must never"
lines become tests that must fail before the code exists. Tests check outcomes, not calls.

## Step 6: Cut the tasks

`TASKS.md` lists tasks in build order. Each task:

- delivers one thin slice a person could see working (never "all the models first");
- names the features and acceptance criteria it covers (`fn-book-for-caller: AC1, AC2`);
- is small: if its title needs "and", or it covers more than three criteria of different
  features, split it;
- names its check: the test that must pass.

Put the riskiest task (the rule most likely to be wrong, or the part least known) first. Add
a checkpoint after every two or three tasks.

## Step 7: Check it

Every live feature appears in at least one task. Every Actions row has an interface. Every
refusal has exactly one error code. Nothing in `design/` contradicts `product/`. Then hand a
sub-agent only `product/` and `design/`, and ask, word for word:

> Adversarial review. Compare design/ with product/. List each: a product rule the design
> breaks or leaves out; an action with no interface or an interface no action needs; a
> refusal with no error code; a task a builder could not start without asking (say what);
> a technology choice with neither a source nor UNVERIFIED. Give the file and line for each.
> If you find nothing, say so.

Fix each issue. One round.

## Step 8: Ask once

Show the person the stack, the main data decisions, the riskiest task and the open
questions, each question with a proposed answer. Ask once and wait. On "yes", mark DESIGN.md
`Status: approved - <date>`.

## Boundaries

- Never change `product/`. Never write application code here.
- Never choose a technology the repository already contradicts.
- Every decision cites a product page, a source or an ADR.

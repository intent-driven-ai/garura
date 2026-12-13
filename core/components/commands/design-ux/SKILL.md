---
name: design-ux
description: Design the screens and flows of a product from its product model - one page per flow (who, where they start, each screen with what it shows, what the person can do, and its empty, loading, error and success states, with the exact error messages), a short design-system page, and the accessibility floor (WCAG 2.2 AA) for each flow - so a builder can build the interface without asking how a screen behaves. Step 2 of doneness, "UX designed". Reads product/ and never changes it. A product with no human-facing surface (a library, an API) gets one page saying so. Use when someone says "/design-ux", "design the UX", "design the screens", or the product model is confirmed and the interface comes next.
user-invocable: true
model: opus
argument-hint: "[--depth light|standard|deep] [#issue]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, Skill, Agent
---

# /design-ux

The product model under `product/` says what the product must do and for whom. This command decides how a person moves
through it on screen: the flows, the screens, every state of every screen, and the accessibility floor. It never
changes `product/`. When the model is silent or wrong, it writes a question, never an edit.

The `author-ux-design` skill does the design work. This command runs the steps, keeps the
check honest, hands the work to fresh eyes and asks the person.

## What it writes

```
design/ux/
  flows/<flow>.md     one page per flow, about 400 words: Features, Who, Entry, Screens with four states, Accessibility
  DESIGN-SYSTEM.md    Follows, Layout grid, Type scale, Colour roles, Spacing, Components used, Shared states
  QUESTIONS.md        Q1, Q2 ... only what product/ does not settle, each with a proposed answer
  NO-SURFACE.md       instead of all the above, only when the product has no human-facing surface
```

And for the run (command standard, rule 9), with `<I>` the issue's folder `.garura/project/issues/<issue>/`:

- `<I>/status/design-ux.json` — the step reached, for resume (local, never committed);
- `<I>/status/design-ux.product-hashes.json` — the fingerprint of `product/` at the start;
- `<I>/runs/design-ux-<time>.md` — the run record (committed);
- `<W>` = `<I>/context/design-ux/` — the run's working files: the brief, the findings, the checks.

The issue is the number the person gives (`/design-ux 42`); else the number in the branch name (`feature/42-...`); else
the folder `_unfiled`. The product folder is `product.base-path` in `.garura/core/config.yaml` (default `product/`). `C`
below is `.claude/skills/design-ux/scripts/check_ux_design.py`, and `<S>` is `.claude/skills/_shared/`.

## Step 0: Resume or start

Read `<I>/status/design-ux.json`. When it names a step that is not `done`, go on from that
step. Otherwise start at Step 1. After each step, write the step's name and the time there.
Both ways, first run `python3 <S>/run_check.py start --command design-ux --issue-dir <I> [--depth <the level typed>]`
(S10). Its `depth` line says how deep this run works; `depth.py` decides that, never you (S12).

## Step 1: Read the model and fingerprint it (S4)

1. Stop with a plain message when `product/_index.yaml` is missing: the product model comes
   first, from `specify-product`.
2. Run `python3 C snapshot --product product/ --out <I>/status/design-ux.product-hashes.json`.
   From here on nothing under `product/` may change (S4); the check in Step 4 proves it.
3. Note the live features (stage not `superseded` or `dropped`) and which of them are still
   `proposed`. A proposed feature is designed, and the brief in Step 6 names it.

## Step 2: Is there a surface? (S3)

Have the `author-ux-design` skill decide, in its `surface` mode, whether any person uses the product through a screen.
When it finds none (a library, an API, a job that runs alone), it writes only `design/ux/NO-SURFACE.md`: what the
product is, the lines of `product/` that say so, and what would change the answer. Run Step 4's check, write the run
record (Step 7), tell the person in one sentence, and stop. Design nothing else (S3).

**The light depth (S12).** Read `<W>/depth.json`. When `highest` is `light`, there is no UX folder to write: the
screen notes are in the feature pages, under "What the person sees and enters". Run Step 4's check, which says whether
each page has them, write the run record (Step 7), tell the person so in one sentence, and stop. When some features
were raised (`parts` says `standard`), design flows for those alone.

## Step 3: Design

**The practice pages (S14).** `start` copied the pages this run must have to `<W>/pages/`; when it is not `ok`, tell
the person its `plain` line and stop. Run `python3 <S>/gather.py brief --command design-ux --issue-dir <I>`, start the
`context-gatherer` agent with the `prompt` line it prints and no other word, and wait for it: it adds the pages this
work needs. Give `<W>/pages/` to each skill as `pages`, and read no other context.

Have the `author-ux-design` skill write `design/ux/` in its `write` mode, with `pages`, the product folder, the
repository's root and `<W>/depth.json`. It groups the live features into flows, writes every flow page (S1), names
each refusal of each feature page in an error state by its row of the Actions table, never its message (S2), states
the accessibility floor for each flow (S5), gives every screen its four states (S7), writes the design-system page
from what the repository already has, with the states every screen shares (S9), and puts what the model does not
settle in `QUESTIONS.md` with a proposed answer (S6).

## Step 4: Check (S1, S2, S3, S4, S5, S6, S7, S9, S11, S12)

Run `python3 C check --product product/ --ux design/ux/ --hashes <I>/status/design-ux.product-hashes.json --depth-file
<W>/depth.json > <W>/check.json` and read the answer.

- `"ok": false`: hand the errors to the skill in its `fix` mode, then run the check again.
  Repeat until it passes. Never edit the script, and never write a file only to pass it.
- An error that a file under `product/` changed (S4): stop. Name the file to the person and
  record it; never put it back yourself, since `product/` may hold their uncommitted work.
- A warning that a refusal has no message goes into `QUESTIONS.md` with a proposed message. A warning that a page is
  long goes to the skill once; over 1.25 times the limit it is an error (S11).

## Step 5: Fresh eyes

`does.rounds` in `<W>/depth.json` says how many rounds: one, or two at the deep depth (S12). Agent:
fresh-eyes-reviewer. Write its brief: the work, the contract (with `product/sources/`) and the questions of
`reference/review-questions.md`, word for word, with `--say "<does.say>"` when it is not empty:

`python3 <S>/agent_brief.py --agent fresh-eyes-reviewer --job review --run <W> --input "the work"=design/ux --input "the contract"=product --text .claude/skills/design-ux/reference/review-questions.md`

Start the agent with the `prompt` line it prints and no other word. Never pass it the skill's summary, your reasoning,
the check's output, or your view that the work is done (the agent's **Never receives** list). Save its answer to
`<W>/review.md`, hand the findings to the skill in `fix` mode, run Step 4 again, and record each finding not fixed
with why it stands. The second round of the deep depth is a new brief, and its answer goes to `<W>/review-2.md`.

## Step 6: One page, then stop for the person (S6, S13)

Write the page by `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md`: the flows, named by what
each person gets done; what the design follows in the repository, or that it found nothing; the messages the design
proposes because the model gives none; the features still `proposed`; and every open question of `QUESTIONS.md`, all at
once (S6). Run `python3 <S>/stop_page.py --command design-ux --issue-dir <I> --draft <W>/stop-draft.md`
and show `<W>/stop.md` exactly as it is (S13).

Then read `human.design-ux` in `.garura/core/config.yaml`:

- `on`: wait for the person's typed reply. Only an explicit yes approves; "sounds good" or "whatever you think" is not
  a yes (`<W>/pages/standards/rules/user-questions.md`). On a correction, have the skill apply it in `fix` mode, run
  Step 4, and show a new page with what changed; do not run Step 5 again. Ask nothing new that the page did not hold.
- `off`: the stop is skipped, with no page; go on.

Record it: `python3 <S>/run_check.py stop --command design-ux --issue-dir <I> --answer "<their words,
as typed>"`, or `--skipped` with the setting off. On a yes, make each answered question one line under
`## Settled` in `QUESTIONS.md` (`- Q<n>: <question>: <answer> (person, <date>)`) and put `Status: approved - <date>` at
the top of `DESIGN-SYSTEM.md` and of every flow page. Never mark them approved without the yes.

## Step 7: Record the run (S8)

Write `<I>/runs/design-ux-<time>.md` with a first line `Stop: human.design-ux <on|off>` and what happened at it, then
four sections: `## Read` (the product pages, the repository's style files), `## Did` (the files
written, the check's rounds, the review's findings and what became of each), `## Decided` (each design decision and
the line it rests on), and `## Left open` (unanswered questions, findings that stand). Run Step 4's check with
`--run-record <that file>` added, and fix the record until it passes. Then close the run (S10):

`python3 <S>/run_check.py check --command design-ux --issue-dir <I> --record <that file>`

It sets the status to `done` only when every step left its output, in order, and the reviewer opened
nothing it may not see. Not `ok`: do the step it names and run it again; what cannot be put right
leaves the run **incomplete**, and the reply says what is missing. Never write `done` by hand.

Reply to the person: the outcome in a sentence, then the flows, then where the files are.

## Boundaries

- Never change `product/`. Never write code, choose a framework or build a component.
- Never draw a screen no live feature asks for.
- Never pass the reviewer anything on its Never receives list.
- Never approve without the person's yes when `human.design-ux` is `on`.

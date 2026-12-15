---
name: design-ux
description: Design the screens and flows of a product from its product model, and show them before anyone says yes - as wires in text, as wireframes to click through in a browser, or as designed pages, by the depth. Each screen has what it shows, what the person can do, and its empty, loading, error and success states with the exact messages; with them a short design-system page and the accessibility floor (WCAG 2.2 AA) for each flow, so a builder can build the interface without asking how a screen behaves. Step 2 of doneness, "UX designed". Reads the product model and never changes it. A product with no human-facing surface (a library, an API) gets one page saying so. Use when someone says "/design-ux", "design the UX", "design the screens", or the product model is confirmed and the interface comes next.
user-invocable: true
model: opus
argument-hint: "[--depth light|standard|deep] [#issue]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, Skill, Agent
---

# /design-ux

The product model under `<product>` says what the product must do and for whom. This command decides how a person moves
through it on screen: the flows, the screens, every state of every screen, and the accessibility floor. It never changes
`<product>`. When the model is silent or wrong, it writes a question, never an edit.

The `author-ux-design` skill does the design work. This command runs the steps, keeps the check honest, hands the work
to fresh eyes and asks the person.

## What it writes

```
<ux>/
  screens/<flow>.md     the source of one flow, about 400 words: what is on each screen, its four states, Accessibility
  screens/<flow>.html   the page a person opens, drawn from that source by a script
  index.html            every flow and screen by person, with the features each serves
  DESIGN-SYSTEM.md      Follows, Layout grid, Bars, Type scale, Colour roles, Spacing, Components used, Shared states
  SCREENS.md            the screens of the features with no flow: a table and, on `wires`, each one drawn in text
  QUESTIONS.md          Q1, Q2 ... only what <product> does not settle, each with a proposed answer
  NO-SURFACE.md         instead of all the above, only when the product has no human-facing surface
```

`B` below is `.claude/skills/design-ux/scripts/build_screens.py`, `C` is `check_ux_design.py` beside it, `<S>` is `.claude/skills/_shared/`, `<I>` the
issue's folder, `<W>` its working folder, `<I>/context/design-ux/`, and `<product>`, `<ux>` and the other places are the paths `start` prints in `places`.

## Step 0: Start (S10, S12, S14)

1. One call: `python3 <S>/run_check.py start --command design-ux [--issue <n typed>] [--depth <the level typed>]` It
   finds the issue (the number typed, else the branch's, else `_unfiled`) and prints its folder as `issue_dir`. It
   copies the practice pages to `<W>/pages/` and prints the settings, and in `depth` what they come to: work by these
   and never decide one yourself (S12). Not `ok`: tell the person its `plain` line and stop. Say the `depth` line, and
   `writer` when it prints one. `waiting`: show that page again.
2. When it prints `gather`, start the `context-gatherer` agent with that line and no other word, and wait for it: it
   adds the pages this work needs. Give `<W>/pages/` to each skill as `pages`, and read no other context (S14).

## Step 1: Read the model and fingerprint it (S4)

1. Stop with a plain message when `<product>/_index.yaml` is missing: the product model comes first, from
   `specify-product`.
2. Run `python3 C snapshot --product <product> --out <checkpoint>/design-ux.product-hashes.json`. From here on nothing
   under `<product>` may change (S4); the check in Step 4 proves it.
3. Note the live features (stage not `superseded` or `dropped`) and which of them are still `proposed`. A proposed
   feature is designed, and the brief in Step 6 names it.

## Step 2: Is there a surface? (S3)

Have the `author-ux-design` skill decide, in its `surface` mode, whether any person uses the product through a screen.
When it finds none (a library, an API, a job that runs alone), it writes only `<ux>/NO-SURFACE.md`: what the
product is, the lines of `<product>` that say so, and what would change the answer. Run Step 4's check, close the run
(Step 7), tell the person in one sentence, and stop. Design nothing else (S3).

**What `screen-flows` says for each feature (S12).** `wireframes` or `designed`: a flow (Step 3). `wires` or `off`: no
flow; those features share one page, `<ux>/SCREENS.md`, which the skill writes in its `screens` mode, with each
screen drawn in text on `wires` (S17). When no feature has a flow, that page is all there is: skip Step 3, run Step 4's
check, then go to Step 6, with no gatherer and no practice page. On `off` there is nothing to look at: close the run
(Step 7), name the page to the person in one sentence, and stop. A feature that a flow of an earlier run already shows
keeps that flow: change its source.

## Step 3: Design

Have the `author-ux-design` skill write `<ux>` in its `write` mode, with `pages`, the product folder, the
repository's root and `<W>/depth.json`. It groups the live features into flows, writes the source of each (S1), names each
refusal of each feature page in an error state by its row of the Actions table, never its message (S2), states the
accessibility floor for each flow (S5), gives every screen its four states (S7), writes the design-system page from what
the repository already has, with the states every screen shares (S9), and puts what the model does not settle in
`QUESTIONS.md` with a proposed answer (S6). Nobody writes HTML by hand. A change to an older design writes the source of
each flow it touches and deletes that flow's `flows/<flow>.md`; the other pages stay as they are (S18).

## Step 4: Draw and check (S1, S2, S3, S4, S5, S6, S7, S9, S11, S12, S15, S16, S17, S18)

In one call: `python3 B --product <product> --ux <ux> --depth-file <W>/depth.json; python3 C check --product <product> --ux <ux> --hashes <checkpoint>/design-ux.product-hashes.json --depth-file
<W>/depth.json > <W>/check.json`, then read both answers. The first draws the HTML, the second checks everything.

- `"ok": false`: hand the errors to the skill in its `fix` mode, then run both again. Repeat until it passes. Never
  edit a script or a drawn page, and never write a file only to pass.
- An error that a file under `<product>` changed (S4): stop. Name the file to the person and record it; never put it back
  yourself, since `<product>` may hold their uncommitted work.
- A warning that a refusal has no message goes into `QUESTIONS.md` with a proposed message. A warning that a page is
  long goes to the skill once; over 1.25 times the limit it is an error (S11).

## Step 5: Fresh eyes

`checks.fresh-review` says how many rounds (S12): none at `off` (go to Step 6), one at `risky` (of the risky features
and what they touch; the script below sees to it) and `once`, two at `twice`. Agent: fresh-eyes-reviewer. Write its
brief: the work, the contract (with `<product>/sources/`) and the questions of `reference/review-questions.md`, word for
word:

`python3 <S>/agent_brief.py --agent fresh-eyes-reviewer --job review --run <W> --input "the work"=<ux> --input "the contract"=<product> --text .claude/skills/design-ux/reference/review-questions.md`

Start the agent with the `prompt` line it prints and no other word, at the `effort` it prints (the Agent tool's
`effort`). The script gives it the sources and leaves the HTML out. Never pass it the skill's summary, your reasoning, the check's output, or your view that the work is done
(the agent's **Never receives** list). Save its answer to `<W>/review.md`, hand the findings to the skill in `fix` mode,
run Step 4 again, and record each finding not fixed with why it stands. A second round is a new brief, and its answer
goes to `<W>/review-2.md`.

## Step 6: One page, then stop for the person (S6, S13)

Write the page by `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md`: the flows, or on `wires`
the screens, named by what each person gets done; under "Full files" first the screens themselves: `- [the screens, to
click through](<ux>/index.html): double-click it, or type open <ux>/index.html`, with the real path, or a link to
`<ux>/SCREENS.md`; what the design follows in the repository, or that it found nothing; the messages the design
proposes because the model gives none; the features still `proposed`; and every open question of `QUESTIONS.md`, all at
once (S6). Show it exactly as it is (S13). Before they see it, run `python3 <S>/stop_page.py --command design-ux
--issue-dir <I> --draft <W>/stop-draft.md` and show `<W>/stop.md`.

`stop`, which start printed from `human.design-ux`:

- `on`: wait for the person's typed reply. Only an explicit yes approves; "sounds good" or "whatever you think" is not a
  yes (`<W>/pages/standards/rules/user-questions.md`, when it was copied). On a correction, have the skill apply it in `fix` mode, run Step
  4, and show a new page with what changed; do not run Step 5 again. Ask nothing new that the page did not hold.
- `off`: the stop is skipped, with no page; go on.

On a yes, record it in their own words: `python3 <S>/run_check.py stop --command design-ux --issue-dir <I> --answer
"<their words, as typed>"`. It keeps the yes in `<evidence>/approvals.md`; not `ok`:
correct the page and show it again. Then make each answered question one line under `## Settled` in `QUESTIONS.md` (`-
Q<n>: <question>: <answer> (person, <date>)`) and put `Status: approved - <date>` under the title of `DESIGN-SYSTEM.md`,
`SCREENS.md` and the source of every flow. Never mark them approved without the yes.

## Step 7: Close the run (S8, S10)

What `evidence` says decides what is written:
- `off`: nothing. Go to the reply.
- `summary`: `python3 <S>/run_check.py check --command design-ux --issue-dir <I> --summary "<at most 100 words: what was
  designed, decided and left open>"` writes the run record and checks the run. Not `ok`: do the step it names and run it
  again, else the run is **incomplete** and the reply says so.
- `full`: the status after each step and the run record, by `_shared/keeping-records.md`. The record has a first line
  `Stop: human.design-ux <on|off>` and what happened at it, then `## Read` (the product pages, the repository's style
  files), `## Did` (the files written, the check's rounds, each finding of the review and what became of it), `##
  Decided` (each design decision and the line it rests on) and `## Left open`. Before the close, run Step 4's check with
  `--run-record <that file>` added, and fix the record until it passes.

Reply to the person: the outcome in a sentence, then the flows, then how to open the screens and where the files are.

## Boundaries

- Never change `<product>`. Never write code, choose a framework or build a component.
- Never draw a screen no live feature asks for.
- Never pass the reviewer anything on its Never receives list.
- Never approve without the person's yes when `human.design-ux` is `on`.

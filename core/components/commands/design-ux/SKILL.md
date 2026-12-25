---
name: design-ux
description: Design the screens and flows of a product from its product model, and show them before anyone says yes - as wires in text, as wireframes to click through in a browser, or as designed pages, by the depth. Each screen has what it shows, what the person can do, and its empty, loading, error and success states with the exact messages; with them a short design-system page and the accessibility floor (WCAG 2.2 AA) for each flow, so a builder can build the interface without asking how a screen behaves. Step 2 of doneness, "UX designed". Reads the product model and never changes it. A product with no human-facing surface (a library, an API) gets one page saying so. Use when someone says "/design-ux", "design the UX", "design the screens", or the product model is confirmed and the interface comes next.
user-invocable: true
model: sonnet
argument-hint: "[<product>] [--depth light|standard|deep] [#issue]"
---

# /design-ux

This command holds the workflow: who does each step, where it stops for the person, and which script checks the result. The
work is the UX designer's, and a script draws the pages a person opens from what it writes. Read no page of the product or
the design yourself, write none, and judge none: what you need to know stands in what the scripts print. Only you speak to
the person.

It leaves, under `<ux>`, the source of each flow in `screens/` with the page drawn beside it and `index.html`, the
design-system page and `QUESTIONS.md`; or, where `screen-flows` draws no flow, `SCREENS.md`; or, for a product no person
uses through a screen, only `NO-SURFACE.md`.

`<S>` below is `.claude/skills/_shared/`, `<C>` is `.claude/skills/design-ux/`, `<I>` the issue's folder, `<W>` its working
folder, `<I>/context/design-ux/`, and `<product>`, `<ux>` and the other places are the paths `start` prints in `places`.

**The loop.** A script that ends a step prints `next`. Do what it says, every time, until it says `go-on`:
- `start`: start the agent it names with the `prompt` line it prints and no other word, on the `model` and at the `effort` it
  prints (the Agent tool's `model` and `effort`; S19). With `wake`, send that line to the UX designer you started before
  instead (SendMessage, with its id). When it cannot be reached, start a new one; the files hold all it needs. Without
  `wake`, always start a new one. Never start a fork. The `fresh-eyes-reviewer` runs on `models.reviewer`, each time a new
  one. When the agent ends, run `python3 <S>/handoff.py next --command design-ux --issue-dir <I>`, with `--role
  fresh-eyes-reviewer` after a review.
- `ask`: your reply is the text in `show`, exactly as it is. Then wait.
- `stop`: tell the person `plain`, and stop.

## Step 1: Start (S4, S10, S12, S21)

`python3 <S>/run_check.py start --command design-ux [--issue <n typed>] [--product <the product typed first>] [--depth <the level typed>]`

`<product>` is the product the work is on: the first word typed when it is not a flag or a number (`/design-ux argus`).
Start takes the one typed, else the one kept for the issue, else the repository's only one; with several and none known it is
not `ok` and names them (S21). It keeps the product for the issue and prints it as `product`, and its places in `places`.

It finds the issue (the number typed, else the branch's, else `_unfiled`) and prints its folder as `issue_dir`, the
settings, and in `depth` what they come to: say that line, work by the settings and never decide one yourself (S12). It
stops with a plain message when there is no product model yet, and fingerprints the model, so the run can prove it changed
nothing (S4). Not `ok`: tell the person its `plain` line and stop.
With `repositories` in its answer, read `<S>/code-apart.md` first: the code is in the team's own folders, and this command only reads it.

## Step 2: The UX designer designs (S1, S2, S3, S5, S6, S7, S9, S11, S12, S17, S18)

Follow the loop from what start printed. The UX designer asks the context for what its role must know (S14), decides first
whether any person uses the product through a screen (S3), and then designs by what `screen-flows` says for each feature: a
flow on `wireframes` and `designed`, one page of screens on `wires` and `off` (S12, S17). It asks no person anything: every
point the model leaves open goes in `<ux>/QUESTIONS.md` with a proposed answer, for the one page at the end (S6).

What the design must hold is the UX designer's job and its skill's: a flow for every live feature (S1), each refusal by its
row of the Actions table (S2), the accessibility floor (S5), the four states of every screen (S7), the design-system page
(S9), and the size of each page (S11). A flow of an earlier design keeps counting until a run writes its source (S18).

## Step 3: Draw and check (S4, S15, S16, S20)

`handoff.py next` runs the command's check, `check_ux_design.py check`, each time an agent's work is done: it draws the
pages from the sources, then checks everything. It names every problem at once, and all of them go to one new UX designer
through the loop, once in a run; when the check still fails after that, or a file under `<product>` changed, it says `stop`
with what fails (S20). So at `go-on` the check passed: never run it again yourself, and never edit a script or a drawn page.

At `go-on`, look at what it printed in `changed`:
- `<ux>/NO-SURFACE.md` alone: there is no screen. Close the run (step 6), tell the person its `says` in one sentence, and stop (S3).
- `screen-flows` is `off` for every feature (start printed it): nothing is drawn. Close the run, name `<ux>/SCREENS.md` to
  the person in one sentence, and stop (S12).

## Step 4: Fresh eyes

`checks.fresh-review` says how many rounds (S12): none at `off`, or where `screen-flows` draws no flow (go to step 5), one
at `risky` (of the risky features and what they touch; the script sees to it) and `once`, two at `twice`. For each round
write the brief, word for word:
`python3 <S>/agent_brief.py --agent fresh-eyes-reviewer --job review --run <W> --input "the work"=<ux> --input "the contract"=<product> --text <C>/reference/review-questions.md`
Start the agent with the `prompt` line it prints and no other word, at the `effort` it prints (the Agent tool's `effort`).
The script gives it the sources of the screens and leaves the HTML out. Never pass it what the UX designer handed in, your
reasoning, or any claim that the work is done. Then follow the loop: with findings, a new UX designer puts them right.

## Step 5: One page, then stop for the person (S6, S13)

`python3 <S>/handoff.py page --command design-ux --issue-dir <I>`, then by the setting `human.design-ux`:

- **`on`:** it makes the one page of at most 600 words, `<W>/stop.md`, checks it as `python3 <S>/stop_page.py --command
  design-ux` does, and says `ask`: what the person approves, the assumptions that matter most, every open question of
  `<ux>/QUESTIONS.md` with its proposed answer, and first under "Full files" the screens with how to open them (S13). Show
  it exactly as it is, and wait. Ask nothing the page does not hold.
- **`off`:** the stop is skipped, with no page; go on.

On an explicit yes: `python3 <S>/run_check.py stop --command design-ux --issue-dir <I> --answer "<their words, as typed>"`. It
keeps the yes in `<evidence>/approvals.md`, settles each open question as proposed, and a script marks the design-system
page, the page of screens and the source of every flow as approved. "Sounds good" or "whatever you think" is not a yes:
ask again as `_shared/asking-a-person.md` says. Not `ok`: do what `plain` says. When they want something changed instead:
`python3 <S>/handoff.py fix --command design-ux --issue-dir <I> --say "<their words, as typed>"`, the loop, and this step
again, without a new review.

## Step 6: Close the run (S8, S10)

What `evidence` says decides what is written:
- `off`: nothing. Go to the reply.
- `summary`: `python3 <S>/run_check.py check --command design-ux --issue-dir <I> --summary "<at most 100 words: what was
  designed, decided and left open>"` writes the run record and checks the run. Not `ok`: do the step it names and run it
  again, else the run is **incomplete** and the reply says so.
- `full`: the status after each step and the run record, by `_shared/keeping-records.md`. The record has a first line
  `Stop: human.design-ux <on|off>` and what happened at it, then `## Read`, `## Did` (the check's rounds, each finding of the
  review and what became of it), `## Decided` (what each agent handed in as its decisions) and `## Left open`. Before the
  close, run `python3 <C>/scripts/check_ux_design.py check --issue-dir <I> --run-record <that file>`, and correct the record
  until it passes.

Reply to the person: the outcome in a sentence, then the flows, then how to open the screens and where the files are.

## Boundaries

- Never change `<product>`. Never write code, choose a framework or build a component.
- Never pass the reviewer anything on its Never receives list, and never approve without the person's yes when
  `human.design-ux` is `on`.
- Never do an agent's work when it fails: start it again, or say what failed.

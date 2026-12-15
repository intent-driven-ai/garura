---
name: design-tech
description: Turn the product model that specify-product wrote into the technical design a builder starts from without asking - the stack with versions and a source for each choice, the structure, how every kept thing is stored, the interfaces as one compact table for each capability with one error format and a code per refusal, the test approach and the risks, in a design a product owner reads in about 20 minutes - plus the project's quality bar and an ADR for each of at most four choices that are truly hard to undo. Asks first for what is not decided yet, such as the language or where it runs. Step 3 of doneness. Never changes the product model and writes no task list. Use when someone types /design-tech, says "design the tech" or "set the quality bar", or the product model is ready and building comes next.
user-invocable: true
model: sonnet
argument-hint: "[--depth light|standard|deep] [issue number]"
---

# /design-tech

This command holds the workflow: who does each step, where it stops for the person, and which script checks the result. A
higher model thinks and a lower one writes (S21): the tech lead decides and outlines each document, and a scriber writes it
from that outline and decides nothing. Read no page of the product or the design yourself, write none, and judge none: what you need to
know stands in what the scripts print. Only you speak to the person.

It leaves `<arch>/DESIGN.md` (about 300 lines and never over 350, so a product owner can review it in about 20 minutes),
the quality bar `<arch>/CONSTRAINTS.md`, and a decision record in `<arch>/adr/` for at most four hard-to-undo choices (S11).

`<S>` below is `.claude/skills/_shared/`, `<C>` is `.claude/skills/design-tech/`, `<I>` the issue's folder,
`<W>` its working folder, `<I>/context/design-tech/`, and `<product>`, `<arch>` and the other places are the paths `start` prints in `places`.

**The loop.** A script that ends a step prints `next`. Do what it says, every time, until it says `go-on`:
- `start`: start the agent it names with the `prompt` line it prints and no other word. With `wake`, send that line to the tech
  lead you started before instead (SendMessage, with its id): its job is not finished and it has read the work already. When
  it cannot be reached, start a new one; the files hold all it needs. Without `wake`, always start a new one. Never start a fork.
  With `agents`, start every one it lists at once, in one message, each with its own `prompt` line and no other word, and say
  `why` in one line when it is there: the outline decides whether the documents are written side by side. The `tech-lead` runs
  on `models.think`, each `tech-scriber` on `models.write`, the `fresh-eyes-reviewer` on `models.reviewer`, each time a new one.
  When the agents end, run `python3 <S>/handoff.py next --command design-tech --issue-dir <I>`, with `--role tech-scriber`
  after the scribers and `--role fresh-eyes-reviewer` after a review.
- `ask`: your reply is the text in `show`, exactly as it is, with `why` before it when there is one. Then wait.
- `stop`: tell the person `plain`, and stop.

## Step 1: Start (S13)

`python3 <S>/run_check.py start --command design-tech [--issue <n typed>] [--depth <the level typed>]`

It finds the issue (the number typed, else the branch's, else `_unfiled` until `/shape-work` files one) and prints its folder
as `issue_dir`, the settings, and in `depth` what they come to: say that line, work by the settings and never decide one
yourself (S14). It fingerprints the product model, so the run can prove it changed nothing (S6), and reads what the
repository already uses, which the tech lead follows (S3). Not `ok`: tell the person its `plain` line and stop.

## Step 2: The tech lead collects, asks and decides; the scribers write

1. Follow the loop from what start printed. The tech lead asks the context for what its role must know, and then either
   hands the finished work in, or what an architect must settle first: an open area of the architecture (front end, back
   end, data, deployment and runtime, sign-in and security), a conflict, or an answer from the model or the web (S16, S18).
2. At `ask`, the person settles them on one page (S7, S15). "Whatever you think" or "sounds good" is not a yes: ask again
   as `_shared/asking-a-person.md` says. Then record their words, each change and each refusal:
   `python3 <S>/run_check.py stop --command design-tech --issue-dir <I> --choices --answer "<their words, as typed>"
   [--change Q2="<what they want instead>" ...] [--refuse Q4 ...] [--remark "<what they say about the questions themselves>"]`
   When the questions are wrong and nothing is settled, run step 5's `handoff.py fix --say` instead: they are asked again, and the context learns (S19).
   It goes on with the loop: the tech lead starts again with the answers, collects what follows from them, decides the rest
   and hands in its decisions with an outline of each document. Then the scribers write them (S21): the design first, and the
   quality bar and the records side by side once it is there, or all at once when the outline says nothing waits. What a
   scriber finds missing goes back to the tech lead as a question, and a new scriber writes that part.

What the work must hold the tech lead decides and the scribers write with their skills: an interface for each action and one code for each refusal
(S1), a source or UNVERIFIED for each choice (S2), storage for each thing kept (S8), a Retry for each interface (S9), and
what someone running it will ask (S17).

## Step 3: Check

`handoff.py next` runs the command's check, `check_tech_design.py`, each time an agent's work is done (S1, S2, S4, S5, S6, S8,
S9, S11, S12, S17, S20). What it names goes to a new scriber through the loop, at most three times; then it says `stop`. So
at `go-on` the check passed: never run it again yourself.

## Step 4: Fresh eyes (S10)

`checks.fresh-review` says how many rounds (S14): none at `off` (go to step 5), one at `risky` (of the risky features and
what they touch; the script sees to it) and `once`, two at `twice`. For each round write the brief, word for word:
`python3 <S>/agent_brief.py --agent fresh-eyes-reviewer --job review --run <W> --input "the work"=<arch>/DESIGN.md --input "the quality bar"=<arch>/CONSTRAINTS.md [--input "a decision record"=<file> ...] --input "the contract"=<product> --text <C>/reference/review-questions.md`
with the records among the files that `changed` named. Start the agent with the `prompt` line it prints and no other word, at
the `effort` it prints (the Agent tool's `effort`). Never pass it what the tech lead handed in, the questions, or any claim
that the design is done. Then follow the loop: with findings a new scriber puts them right, and what needs a decision goes
to the tech lead (S21).

## Step 5: One page, then ask once (S7, S15)

`python3 <S>/handoff.py page --command design-tech --issue-dir <I>` accepts the record of each choice the person settled in
step 2 (S5), and then, by the setting `human.design-tech`:

- **`on`:** it makes the one page of at most 600 words, `<W>/stop.md`, checks it as `python3 <S>/stop_page.py --command
  design-tech` does, and says `ask`. The page holds what is built and why, each decision with whether its record was accepted when the person settled it
  or waits for this yes, every open question with its proposed answer, and links to the files.
- **`off`:** nobody is asked. The proposed answers hold, and every record no person approved stays proposed.

On an explicit yes: `python3 <S>/run_check.py stop --command design-tech --issue-dir <I> --answer "<their words, as typed>"`. It
keeps the yes in `<evidence>/approvals.md`, accepts the records, marks the design and the quality bar as approved, and names the bar in `<notes>`, never in the project's own CLAUDE.md. Not `ok`:
do what `plain` says. When they want something changed instead:
`python3 <S>/handoff.py fix --command design-tech --issue-dir <I> --say "<their words, as typed>"`: a change of mind is a
decision, so the tech lead takes it and the scribers write it. Then the loop, and this step again.

## Step 6: Close the run (S13)

What `evidence` says decides what is written:
- `off`: nothing. Go to the reply.
- `summary`: `python3 <S>/run_check.py check --command design-tech --issue-dir <I> --summary "<at most 100 words: what was
  designed, decided and left open>"` writes the run record and checks the run. Not `ok`: do the step it names and run it
  again, else the run is **incomplete** and the reply says so.
- `full`: the status after each step and the run record, by `_shared/keeping-records.md`: what each agent handed in (its
  `says`, decisions and notes), each finding and what was done with it, the questions and their answers.

Reply to the person in plain words: what the product will be built with and why, what the quality bar holds, which
decisions wait for their yes, and that `/shape-work` comes next. File paths go after.

## Boundaries

- Never change `<product>`. Never write application code or a task list here.
- Never do an agent's work when it fails: start it again, or say what failed.

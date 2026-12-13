---
name: design-tech
description: Turn the product model that specify-product wrote into the technical design a builder starts from without asking - the stack with versions and a source for each choice, the structure, how every kept thing is stored, the interfaces as one compact table for each capability with one error format and a code per refusal, the test approach and the risks, in a design a product owner reads in about 20 minutes - plus the project's quality bar (CONSTRAINTS.md) and an ADR for each of at most four choices that are truly hard to undo. Step 3 of doneness. Never changes product/ and writes no task list. Use when someone types /design-tech, says "design the tech" or "set the quality bar", or the product model is ready and building comes next.
user-invocable: true
model: opus
argument-hint: "[--depth light|standard|deep] [issue number]"
---

# /design-tech

The product model under `product/` says what the product must do. This command decides how it will be built, so a coding
agent can start without asking. It never changes `product/`: when the model is wrong or silent, that becomes a question,
not an edit. It writes no application code and no task list; `/shape-work` cuts the tasks next.

What it writes:

```
design/DESIGN.md      stack, structure, data, interfaces, errors, tests, decisions, risks
CONSTRAINTS.md        the quality bar, at the repo root, where every later command reads it
docs/adr/NNN-*.md     one proposed ADR per truly hard-to-undo choice, at most four (the project's ADR folder)
```

Size budget (S11): `design/DESIGN.md` is about 300 lines and never over 350 lines, so a product owner can review it in
about 20 minutes while a builder can still start; an ADR is about 350 words. Every other choice is one line in the
Decisions table, not an ADR.

`<C>` below is this command's folder (`.claude/skills/design-tech/`), `<S>` is `.claude/skills/_shared/`, `<I>` the
issue's folder, `.garura/project/issues/<issue>/`, and `<W>` its working folder, `<I>/context/design-tech/`.

## Step 1: Start

1. Find the issue: the `#n` typed after the command, else the number in the branch name
   (`feature/<n>-...`), else the folder `_unfiled` until `/shape-work` files the issue.
2. Write `<I>/status/design-tech.json` with `{"step": 1, "started": <time>}`. If it already says a
   later step, resume there and say so. Update it at the end of each step. Then run
   `python3 <S>/run_check.py start --command design-tech --issue-dir <I> [--depth <the level typed>]` (S13). Its `depth`
   line says how deep this run works; `depth.py` decides that, never you (S14).
3. Stop if `product/` does not exist: say plainly that `/specify-product` comes first.
4. Fingerprint the product model, so the run can prove it changed nothing (S6):
   `python3 <C>/scripts/check_tech_design.py snapshot --product product --out <I>/status/design-tech-product.json`
5. Read what the repository already uses (S3):
   `python3 <C>/scripts/check_tech_design.py detect --repo .`
   Keep the answer for steps 3 and 4.

## Step 2: Read what is settled

Read `product/README.md`, `product/DATA.md`, every live capability's Actions table and every live feature page. Skip
pages marked superseded or dropped. Read the repository's existing code, an existing `design/`, `CONSTRAINTS.md` and
the ADR folder: they are decisions already made. When `product/` holds UX pages from `/design-ux`, read them too.

**The practice pages (S16).** `start` copied the pages this run must have to `<W>/pages/`; when it is not `ok`, tell
the person its `plain` line and stop. Run `python3 <S>/gather.py brief --command design-tech --issue-dir <I>`, start
the `context-gatherer` agent with the `prompt` line it prints and no other word, and wait for it: it adds the pages
this work needs. Give `<W>/pages/` to each skill as `pages`, and read no other context.

## Step 3: Write the design

Use the `author-tech-design` skill. Hand it `pages`, the paths of `product/` and the repository, and the `detect`
answer. It writes `design/DESIGN.md` within the size budget and returns the truly hard-to-undo choices (at most four)
and its open questions. It looks each stack choice up once, in one official page. It follows the stack the repository
and the person already chose (S3), cites a source or says UNVERIFIED for every choice (S2), maps every DATA.md thing
to storage with its protecting rules in the data layer (S8), and gives every Actions row its interface, every refusal
one code from one error list (S1), every interface its Retry line (S9), and under "Watching it run" says what someone
running the product will ask and which log, measure or alert answers it (S17).

## Step 4: Write the quality bar

Use the `author-quality-floor` skill. Hand it `pages`, the `detect` answer and the design's stack and test
command. When `CONSTRAINTS.md` already exists and nobody asked to change it, the skill reads it and changes nothing.
Otherwise it writes `CONSTRAINTS.md` with the Floor, Enforced (a tool and a command on every row), Measured and
Exceptions sections (S4), and returns at most four questions, each with its guess and its default. Every outside check
in the Enforced table runs on the change since the base branch, never on the whole repository history: a secret
scanner reads the branch's commits (`gitleaks git --log-opts="<base>..HEAD" --redact`) (S12).

## Step 5: Record the hard-to-undo choices

For each of the at most four hard-to-undo choices the design returned (the platform or language, the primary data
store, where it runs, sign-in), use the `author-decision` skill once, with `pages`, the decision, its cited reasons, the
alternatives and why each lost, and what it affects. Each ADR is written `Proposed` (S5). Write at most four ADRs in
one run; a fifth choice is one line in the Decisions table instead (S11). Add a link to each under `## Decisions` in
`design/DESIGN.md`. A record whose business intent check says `instance` means the product would have to change: it
becomes a question for the person, and the design does not rely on it. Save the list of the ADR files, or `[]`, to
`<W>/adrs.json`.

## Step 6: Check, then fresh eyes

1. Run the check and fix every error it names, until it passes (S1, S2, S4, S5, S6, S8, S9, S11, S12, S17):
   `python3 <C>/scripts/check_tech_design.py check --product product --design design --constraints CONSTRAINTS.md --snapshot <I>/status/design-tech-product.json --repo . > <W>/check.json`
   Each S3 warning is either named in the design or explained under Risks.
2. `does.rounds` in `<W>/depth.json` is 0 at the light depth (go to step 7), 1 at standard or when a feature was raised,
   2 at deep (S14). Write the brief of the `fresh-eyes-reviewer` agent: the work (`design/`, `CONSTRAINTS.md` and the new
   ADRs), the contract (`product/`, sources included) and the questions, word for word (S10), with `--say "<does.say>"`
   when it is not empty:
   `python3 <S>/agent_brief.py --agent fresh-eyes-reviewer --job review --run <W> --input "the work"=design --input "the quality bar"=CONSTRAINTS.md [--input "an ADR"=<file> ...] --input "the contract"=product --text <C>/reference/review-questions.md`
   Start the agent with the `prompt` line it prints and no other word. Never pass it the skills' answers, this run's
   notes, the open questions or any claim that the design is done. Save its answer to `<W>/review.md`.
3. Fix each problem it lists, through the skill that wrote that part, and run the check once more. The second round of
   the deep depth is a new brief, and its answer goes to `<W>/review-2.md`. Carry anything left into step 7.

## Step 7: One page, then ask once (S7, S15)

Gather every open question from steps 3 to 6 into one list: the design's questions, the quality bar's questions (at
most four, each with its default), any ADR folder conflict, and anything the review left. Drop every question the
product, the repository or the context already answers. Write each one to `<I>/context/grounding-questions.md` before
showing it (`<W>/pages/standards/rules/user-questions.md`). Then read `human.design-tech` in `.garura/core/config.yaml`.

- **`on`:** write the page by `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md`: what the
  product is built with and why, where its data lives, what the quality bar holds and each proposed ADR in one line,
  then every question at once, each with its proposed answer and what it rests on (S7). Run
  `python3 <S>/stop_page.py --command design-tech --issue-dir <I> --draft <W>/stop-draft.md`, show `<W>/stop.md` exactly
  as it is, and wait for their reply (S15). "Whatever you think" or "sounds good" is not a yes: ask again as the shared
  rule says. Fold each answer in, rerun the check, and show a new page with what changed.
- **`off`:** the stop is skipped, with no page: apply the defaults the questions carry, and leave every ADR `Proposed`.

Record it: `python3 <S>/run_check.py stop --command design-tech --issue-dir <I> --answer "<their words, as typed>"`,
or `--skipped` with the setting off.

On an explicit yes:

1. Mark `design/DESIGN.md` `Status: approved - <date>` and set `Last reviewed:` in `CONSTRAINTS.md`.
2. For each ADR the person accepted, run
   `python3 .claude/skills/author-decision/scripts/adr.py accept --adr <file> --by "<the person's role>" --date <date>`,
   then `adr.py pointer` on each older ADR it supersedes or amends, then `adr.py index --dir <adr folder> --out <adr
   folder>/_index.md`. An ADR the person rejects is set to `Rejected` and the design part that rested on it is redone.
3. Add the line "Read CONSTRAINTS.md before writing code. Do not weaken it to make a change
   pass." to the project's `CLAUDE.md` or `AGENTS.md` when it is not there.

## Step 8: Record the run

Write `<I>/runs/design-tech-<time>.md`: what it read (product pages, repository files), what it
wrote, each decision with what it rests on, the review's findings and what was done with each, the questions and their
answers, and what is left open. Then close the run, which adds the depth to the record:
`python3 <S>/run_check.py check --command design-tech --issue-dir <I> --record <that file>` (S13).
It sets the status to `done` only when every step left its output, in order, and the reviewer opened nothing it may not
see. Not `ok`: do the step it names and run it again; what cannot be put right leaves the run **incomplete**, and the
reply says what is missing. Never write `done` by hand.

Reply to the person in plain words: what the product will be built with and why, what the quality bar holds, which
decisions wait for their yes, and that `/shape-work` comes next. File paths go after.

## Boundaries

- Never change `product/`. Never write application code or a task list here.
- Never choose a technology the repository already contradicts.
- Every decision cites a product page, an official source, an ADR, or an assumption tag.

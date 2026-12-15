---
name: specify-product
description: Turn what a person gives (a brief, a document, plain words, or a change of mind) into the product model - business intents, domains, capabilities with an Actions table, features that each hold their own Intent, Context and Expectation, DATA.md, assumptions and open questions - with every rule and number traced to a source line or tagged as an assumption, and keep it current when the person changes something. Interviews the person one question at a time when the input is too thin, and refines an idea into a one-pager when it is not yet a need. Use when someone says "specify this", hands over a description of a product, or changes a decision about one.
user-invocable: true
argument-hint: "[--interview] [--depth light|standard|deep] [#issue] <brief, file or plain words>"
---
# /specify-product

A product owner tells you what they want. This command writes it down under `<product>` so that the owner trusts it as
the record of what they asked, and a builder can start from it without asking again. It writes what the product must do
and for whom, never how to build it. What it must do and never do is in `reference/ice.md`; how to write the model is in
the `author-product-spec` skill.

## Step 0: Read the input and start (S11, S14, S17, S19)

1. **The issue.** `#<n>` in the arguments, else the number in the branch name (`<prefix>/<n>-...`), else `_unfiled`
   (S11). `<I>` is the issue's folder, `<W>` is `<I>/context/specify-product/` and `<S>` is
   `.claude/skills/_shared/`; `<product>` and the other places are the paths that the start prints in `places`.
2. **The input.** Copy what the person gave into `<W>/input/` as it is (words typed in chat go in `statement-<date>.md`,
   word for word). If `<product>` exists, this run is a **change**.
3. **The mode**, one of these, in this order:
   - **interview** (S2) when the person typed `--interview`, or when the input cannot name all three of: the user, the
     need, and a measure of success;
   - **refine** (S3) when the input is an idea, not a need: it names a solution or a concept ("an app that ...", "what
     if we ...") and leaves open which shape it should take;
   - **write** otherwise, and for every change.
4. **Start**, in one call:
   `python3 <S>/run_check.py start --command specify-product --issue-dir <I> --mode <mode> [--depth <the level typed>]`
   It copies the practice pages to `<W>/pages/` and prints the settings, each with its value, and in `depth` what they
   come to; work by these and never decide one yourself (S17). Not `ok`: tell the person its `plain` line and stop. Say
   the mode with its reason, the `depth` line, and `writer` when it prints one, in one line each.
5. **The gatherer (S19).** Start the `context-gatherer` agent with the `gather` line and no other word, at `gather_effort`, and wait for it:
   it adds the pages this work needs. Give `<W>/pages/` to each skill as `pages`, and read no other context.
6. `waiting`: show that page again. An answered question in `<I>/context/grounding-questions.md` is a fact, not asked
   again.

## Step 2a: Interview mode (S2)

Follow `_shared/asking-a-person.md` for the words, and `<W>/pages/standards/rules/user-questions.md` (the
want-versus-should-want check and what counts as a yes).

1. Write your hypothesis in one sentence and a confidence number. Below about 70 %, say on the same line what is still
   missing.
2. Ask **one question at a time**. After each, say what you would guess and why. Wait for the answer before the next
   question. Record each question and answer in `<I>/context/grounding-questions.md` before you show the next.
3. When an answer sounds like best practice rather than a want ("scalable", "the standard way"), ask: "Suppose nobody
   would ever ask you to defend this. What would you pick?"
4. Stop asking when you can predict the person's reaction to the next three questions. After several rounds with no rise
   in confidence, say that something basic is missing and ask whether to step back.
5. Restate the intent in 5 to 8 lines, in the person's words: Outcome, User, Why now, Success, Constraint and Out of
   scope. Then ask "Is this right, wrong, or what would you change?"
6. Go on only after an **explicit yes**. "Whatever you think", "sounds good" and silence are not a yes. Fold each
   correction in and restate.

The confirmed restatement, with the questions and answers, becomes the source `interview-<date>.md`. Then go to refine
mode if the confirmed intent is still an idea, else to Step 3.

## Step 2b: Refine mode (S3)

1. Ask the 3 to 5 sharpening questions together, once, by `_shared/asking-a-person.md`: who it is for, what success
   looks like, the real limits, what was tried, why now.
2. Hand the idea and the answers to the `propose-intent-options` skill in **widen** mode. Show its "How might we"
   statement and its 5 to 8 variations; ask which ones speak to the person.
3. Hand their reaction to the same skill in **narrow** mode. Show the 2 or 3 directions, each with its value, its
   hardest part and the assumptions it bets on; ask which direction to take.
4. Hand the choice to the skill in **one-pager** mode, show the one-pager, and wait for an explicit yes. It becomes the
   source `one-pager-<date>.md`. No model page is written before it.

## Step 3: Write the model (S1, S4, S6, S8)

Give the `author-product-spec` skill: `pages`, the source files to keep, whether this is a new model or a change, the
answers already given, and the `depth` line. The skill writes or changes `<product>` (with the screen notes in each
feature page where `screen-flows` is `wires` or `off`, S17) and returns its open questions, its assumptions that matter most, and for
a change the decisions it applied and the parts it superseded. Only you ask the person.

## Step 4: Check until clean

Run `python3 .claude/skills/specify-product/scripts/check_product_model.py <product> --issue-dir <I> > <W>/check.json`
and read it. Hand every error back to `author-product-spec` to fix, and run the check again until it reports `"ok":
true`. `[criteria]` (S13): the label is exactly `Acceptance criteria:`, alone on its line. `[refusal]` (S15): each
refusal has one message, in the Actions table, and every page names its row. `[size]` (S16): a page, an assumption or a
question is too long. Warnings go to the skill once; those it keeps get a line in `ASSUMPTIONS.md` saying why, except
`[size]`. Never edit the script to pass.

## Step 5: Doubt it with fresh eyes (S9)

1. `settings.rounds` in `<W>/check.json` says how many rounds, now that the features are known: 0 (skip to Step 6), 1 or
   2 (S17). With `checks.fresh-review` on `risky`, the reviewer reads the risky features and what they touch; the script
   below sees to it.
2. Write the brief of the `fresh-eyes-reviewer` agent: only `<product>` (sources included) and the questions, word
   for word. It never receives your reasoning, the skill's notes, `<W>`, the run record, or your view of the model.
   `python3 <S>/agent_brief.py --agent fresh-eyes-reviewer --job review --run <W> --input "the model and its sources"=<product> --text .claude/skills/specify-product/reference/review-questions.md`
   Start the agent with the `prompt` line it prints and no other word, at the `effort` it prints (the Agent tool's
   `effort`). Save its answer to `<W>/review.md`.
3. Hand its findings to `author-product-spec` to fix, or to record in `ASSUMPTIONS.md` why the line stands; then run
   Step 4 again. A second round gets a new brief, and its answer goes to `<W>/review-2.md`.

An assumption never narrows, widens, adds an exception to or limits in time a rule a source states (S12): that is a
question, and the page keeps the rule as written, the question's default.

## Step 6: One page, then confirm (S5, S7, S10, S18)

Write the page by `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md`: the intents with their
proof, how many capabilities and features, the assumptions that matter most, and every open question of
`<product>/QUESTIONS.md`, each with its proposed answer and what it rests on, or with none and why (S7). For a change,
what changed. Show it exactly as it is, and wait for the person's reply. Before they see it, run `python3 <S>/stop_page.py
--command specify-product --issue-dir <I> --draft <W>/stop-draft.md` and show `<W>/stop.md`.

- **`human.specify-product: off`:** write no page, do not wait and confirm nothing. Stages stay `proposed`; the reply
  says the stop was skipped and lists the open questions (S10).
- **An explicit yes with no corrections:** run `python3 .claude/skills/specify-product/scripts/set_stage.py <product>
  --stage confirmed --date <date> --ids <the parts it covers>` (or `--all-proposed`), run Step 4 only, and skip Step 5
  (S5).
- **A correction:** hand it to `author-product-spec`, run Steps 4 and 5, and show a new page with what changed.
- **A dropped part:** run the same script with `--stage dropped --why "<their reason>"`.
- Answers go into `<product>/QUESTIONS.md`, one line each under Settled, and into `README.md` under Decisions.

Never confirm without the person's explicit yes. On a yes, before `set_stage.py`, record it in their own words:
`python3 <S>/run_check.py stop --command specify-product --issue-dir <I> --answer "<their words, as typed>"`
It keeps the yes in `<evidence>/approvals.md`.

## Step 7: Close the run (S11, S14)

What `evidence` says decides what is written:
- `off`: nothing. Go to the reply.
- `summary`: `python3 <S>/run_check.py check --command specify-product --issue-dir <I> --summary "<at most 100 words:
  what was written, decided and left open>"` writes the run record and checks the run. Not `ok`: do the step it names
  and run it again, else the run is **incomplete** and the reply says so.
- `full`: the status after each step (`step`, `mode`, `review_round`) and the run record, by
  `_shared/keeping-records.md`: the sources read, the mode and why, what was written or changed, the decisions applied
  and the parts superseded, the check's last result, each finding of the review and what was done about it, the stop,
  and what is left open.

Reply to the person in their words: what the model now says and what waits on them. Paths go after, never first.

## Boundaries

- Always: keep sources byte for byte; trace or label; personas, never real names.
- Ask first: dropping a need a source states; changing a number a source gives.
- Never: name a technology or say how to build it; hold open a decision the person stated; confirm without the person's
  explicit yes; ask a question an earlier answer settles.

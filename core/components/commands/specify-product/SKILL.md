---
name: specify-product
description: Turn what a person gives (a brief, a document, plain words, or a change of mind) into the product model - business intents, domains, capabilities with an Actions table, features that each hold their own Intent, Context and Expectation, DATA.md and open questions - with every rule and number traced to a source line and nothing guessed, keep it current when the person changes something, and show the person one page - what is asked, why it is needed, and every line that changes, in the tree of intent, capability and feature - before they say yes. A bug changes nothing in the model, and the lines it breaks are kept with the issue for /fix-work. Interviews the person one question at a time when the input is too thin, and refines an idea into a one-pager when it is not yet a need. With --from-code it builds the model of a product that exists from its code, tests and documents - a map first, then one capability at a time, each line citing the test, code or document behind it. Use when someone says "specify this", hands over a description of a product, or changes a decision about one.
user-invocable: true
model: sonnet
argument-hint: "[<product> | --product <new product>] [--interview | --from-code] [--depth light|standard|deep] [#issue] <brief, file or plain words>"
---
# /specify-product

This command holds the workflow: who does each step, where it stops for the person, and which script checks the result. The
work is the product manager's: it writes down what the product must do and for whom, never how to build it. Read no page
of the product yourself, write none, and judge none: what you need to know stands in what the scripts print. Only you speak
to the person.

`<S>` below is `.claude/skills/_shared/`, `<C>` is `.claude/skills/specify-product/`, `<I>` the issue's folder, `<W>` its
working folder, `<I>/context/specify-product/`, and `<product>` and the other places are the paths `start` prints in `places`.

**The loop.** A script that ends a step prints `next`. Do what it says, every time, until it says `go-on`:
- `start`: start the agent it names with the `prompt` line it prints and no other word, on the `model` and at the `effort` it
  prints (the Agent tool's `model` and `effort`; S20). With `wake`, send that line to the product manager you started before
  instead (SendMessage, with its id): its job is not finished and it has read the work already. When it cannot be reached,
  start a new one; the files hold all it needs. Without `wake`, always start a new one. Never start a fork. The
  `fresh-eyes-reviewer` runs on `models.reviewer`, each time a new one. When the agent ends, run
  `python3 <S>/handoff.py next --command specify-product --issue-dir <I>`, with `--role fresh-eyes-reviewer` after a review.
- `ask`: your reply is the text in `show`, exactly as it is, with `why` before it when there is one. Then wait.
- `stop`: tell the person `plain`, and stop.

## Step 1: Keep the input and start (S11, S17, S29)

1. `<I>` is the folder of the issue: the issue in the arguments (#12 or PAY-123), else the one in the branch's name (`<prefix>/<n>-...`), else
   `.garura/project/issues/_unfiled` (S11).
2. Copy what the person gave at the start into `<W>/input/` as it is (words typed in chat in `statement-<date>.md`, word for
   word; with only an issue typed, its title and text in `issue-<n>.md`). A later correction goes through `handoff.py fix --say` or `from_code.py answer --say`, never into `input/`.
3. `python3 <S>/run_check.py start --command specify-product --issue-dir <I> --first-word <the first word typed> [--product
   <the name after --product>] [--depth <the level typed>] [--mode interview]`, with `--mode interview` only when the person
   typed `--interview`, `--mode from-code` only when they typed `--from-code` (then the input names the repositories and
   documents to read, and step 2 is the one from code). The model goes in the folder of its product (S29): the one after
   `--product` (a new product is made), else the first word when it names one (`first_word: product`), else the issue's,
   else the only one. With `needs: product` there is no product yet: ask the person `show`, then run start again with
   `--product <their name, or `default` on a plain yes>`. It prints `product`, the settings, and in `depth` what they come
   to: say that line, work by the settings and never decide one yourself (S17). With `repositories`, read `<S>/code-apart.md`:
   the code is in the team's own folders, and is only read. Not `ok` otherwise: tell the person its `plain` line and stop. Then `python3 <C>/scripts/features.py keep --issue-dir <I>` keeps what the person gave with the issue, where the model cites it (S33); not `ok`: say its `plain` and stop.

## Step 2: The product manager interviews, refines and writes (S1, S2, S3, S4, S6, S8, S12)

1. Follow the loop from what start printed. The product manager asks the context for what its role must know (S19), and
   then either hands the finished model in, or one point the person must settle first: an interview question with its
   guess, the restatement of their intent, the options of an idea, or its one-pager (S2, S3). These are asked whatever
   `human.specify-product` says: that setting is the stop at the end.
2. At `ask`, show the page. "Whatever you think" or "sounds good" is not a yes: ask again as `_shared/asking-a-person.md`
   says. Then record their words, and as a change each answer that is not a plain yes to what was proposed:
   `python3 <S>/run_check.py stop --command specify-product --issue-dir <I> --choices --answer "<their words, as typed>"
   [--change Q2="<their answer>" ...] [--remark "<what they say about the questions themselves>"]`
   When the questions are wrong and nothing is settled, run step 5's `handoff.py fix --say` instead: they are asked again.
   It goes on with the loop: the product manager is woken with the answer while its job is not finished, asks the next
   point, or writes.

What the model must hold is the product manager's job and its skills': a source line for every rule and a question where there is none (S1, S12), a
superseded stub for what a decision replaced (S4) and no technology (S6). It reads the issue, the code and the model before it writes, and leaves the short analysis in `<W>/analysis.json` (S33).
Not from code, at `go-on` run `python3 <C>/scripts/features.py kind --issue-dir <I>` once. At `stop` it is a bug (S8): nothing of the model changed. Go to step 6, and reply with its `plain`.

## Step 2, from code: the map, then one capability at a time (S22, S23, S24, S25, S27, S28, S30, S31, S32)

With `--mode from-code`, `start` says `go-on`: nothing is written before the map. From then on, at every `go-on` of
`handoff.py next`, run `python3 <C>/scripts/from_code.py next --issue-dir <I>` and follow the loop, until it says `go-on`.
1. It starts the product manager on the map: what a user or another system can reach, followed through the calls and
   events behind it across every service and repository named. How to find entry points for the stack, the product
   manager asks the context; the check holds the map to its shape (S22).
2. At `ask` show the page exactly as it is: first the map, before any feature page (S22), then one short page for each
   capability (S23), which says first what it does today, never a count (S30), and whose yes confirms that capability's
   page, none of its features, and each business intent whose capabilities are then all confirmed (S5); the next
   capability's pass follows. Record what the person says with `python3 <C>/scripts/from_code.py answer --issue-dir <I>
   --answer "<their words, as typed>" [--leave C3 ...] [--change Q4="<their answer>" ...] [--recommend R1=approve
   --recommend R2="reject, <their why>" ...] [--say "<what is wrong, as typed>"]`:
   `--leave` for a capability of the map they leave out, `--change` for a question they answer otherwise, `--recommend`
   for each recommendation they approve or reject (a plain yes decides none; S25), `--say` when the map or the pages are
   wrong (then nothing is confirmed, no question is settled but those `--change` answers, and the page is asked again).
3. Once every capability's page is answered, the features, capability by capability in the map's order (S32), on pages
   of their own: each in one line, F1, F2 ..., with what it does today and whether a test proves it, each question about a feature under its label (S32). The person answers each by its label;
   record it with the same `answer`, one `--feature` for each label they named, as they said it: `F1=yes`, `F3="no,
   <their why>"`, `F2="<their answer to its question>"`, and `--rest yes` when they said yes to every feature they did not
   name. A no with no reason is refused: ask why. Only a feature they said yes to is confirmed.
4. Each capability is its own pass: a new product manager writes its pages and its questions, citing each line's test,
   code or document with its file and line and the commit it was read at; whatever the code and a document disagree on goes to the person
   (S24, S25, S27, S28). What only a document lists, or what was built and dropped, is a recommendation on the capability's
   page, never a page until the person approves it (S25); the whole commit history is searched for it only at the deep
   depth, as the brief says (S31). It is never woken after it handed in `done`, and the check's round of fixes counts once in each pass.
   Each later brief carries what the person answered on the map and on earlier pages, as decisions for the whole model; a
   question resting only on one is refused before its page is shown and goes back to a new product manager once (S23).
   A page the page check refuses goes back the same way once, with the check's reason, and only a kept page waits (S23).
   The page names no business intent: no "Serves" line (S30).
At `go-on` every capability is written and its features were put to the person: go on with step 3.

## Step 3: Check (S13, S15, S16, S21)

`handoff.py next` runs the command's check, `check_product_model.py`, each time the product manager's work is done (S1,
S4, S6, S12, S13, S15, S16). It names every problem at once, and all of them go to one new product manager through the
loop, once in a run; when the check still fails after that, it says `stop` with what fails (S21). So at `go-on` the check
passed: never run it again yourself.

## Step 4: Fresh eyes (S9, S17)

`checks.fresh-review` says how many rounds (S17): none at `off` (go to step 5), one at `risky` (of the risky features and
what they touch; the script sees to it) and `once`, two at `twice`. For each round write the brief, word for word:
`python3 <S>/agent_brief.py --agent fresh-eyes-reviewer --job review --run <W> --input "the model and its sources"=<product> --input "what the person gave"=<I>/context/sources --text <C>/reference/review-questions.md`
Start the agent with the `prompt` line it prints and no other word, at the `effort` it prints (the Agent tool's `effort`).
Never pass it what the product manager handed in, your reasoning, or any claim that the model is done (S9).
From code (S26), first run `python3 <C>/scripts/from_code.py lines --issue-dir <I>` and add to the brief `--input "the lines the
pages cite"=<W>/cited-lines.md --text <C>/reference/review-from-code.md`: the reviewer checks each claim against its line. Then follow
the loop: with findings, a new product manager puts them right.

## Step 5: One page, then confirm (S5, S7, S10, S18)

`python3 <S>/handoff.py page --command specify-product --issue-dir <I>`, then by the setting `human.specify-product` (S5, S32):

- **`on`:** it makes the one page, `<W>/stop.md`, checks it as `python3 <S>/stop_page.py --command specify-product` does, and says `ask`. The
  page says what is asked, each part its yes confirms and each it leaves proposed, why it is needed, every line that changes in one tree, and every open
  question of this change (S7, S18, S33); when it was shown before, their corrections and a mark on what changed since. Its `diff` blocks colour what was and what is gone red.
  From code it names what the yes confirms, and every open question. Show it exactly as it is, and wait.
- **`off`:** nobody is asked, and nothing is confirmed: show the page when there is a `show`, and go on. The reply says the stop was skipped, and that questions are open (S10).

On an explicit yes: `python3 <S>/run_check.py stop --command specify-product --issue-dir <I> --answer "<their words, as typed>"`. It
keeps the yes in `<evidence>/approvals.md`, and a script confirms only the parts the page named, its features too, and each business intent whose capabilities
are all confirmed, settles each question the page asked as proposed and runs the check only, with no agent (S5, S32). Not `ok`: do what `plain` says. When they say yes and refuse a feature in the same reply: in place of that line, `python3 <C>/scripts/features.py refuse --issue-dir <I> --answer
"<their words, as typed>" --feature fn-x="<their why>" [--feature ...]`, by the feature's id on the page, and the loop (S32). A no with no reason is refused: ask why.
When they correct something, or answer a question otherwise, also when they refuse a feature beside it: `python3 <S>/handoff.py fix --command specify-product --issue-dir <I> --say "<their words,
as typed>"`, the loop, and this step again, without a new review. Nothing is confirmed before their yes to that page. Never confirm without the person's explicit yes.

Not from code, after the yes: `python3 <C>/scripts/features.py next --issue-dir <I>`, and the loop, again at each `go-on` of `handoff.py next`, until it says `go-on` itself.
No page asks about the features again (S32). With `ask` and `again`, a line changed after the yes: it is the last page once more, answered as above. Its `plain` at `go-on`
names what changed because of a refusal, and each part still not confirmed: say it.

## Step 6: Close the run (S11, S14)

What `evidence` says decides what is written:
- `off`: nothing. Go to the reply.
- `summary`: `python3 <S>/run_check.py check --command specify-product --issue-dir <I> --summary "<what
  was written, decided and left open>"` writes the run record and checks the run. Not `ok`: do the step it names and run it
  again, else the run is **incomplete** and the reply says so.
- `full`: the status after each step and the run record, by `_shared/keeping-records.md`: the way of working the product
  manager chose and why (its `says`), what each agent handed in (its decisions and notes), each finding of the review and
  what was done with it, the stop, and what is left open.

Reply to the person in their words: what the model now says and what waits on them. Paths go after, never first. From
code, say too that `python3 <C>/scripts/from_code.py drift` names every page whose cited lines changed since (S27).

## Boundaries

- Never name a technology or say how to build it. Never confirm without the person's explicit yes.
- Never do an agent's work when it fails: start it again, or say what failed.

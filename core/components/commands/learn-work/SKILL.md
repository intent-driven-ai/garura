---
name: learn-work
description: After work merges, for one issue or a range of merged pull requests, write down what it taught and record the person's acceptance. A script collects what happened - the merged commits and their tasks, review-work's and validate-work's verdicts, fix-work runs, the "Seen, left alone" and "Left open" lists, the "To set up" items, docs that drifted from the code. Each lesson is drafted as a rule ("when X, do Y, because Z") that cites that evidence, and sorted into the project's context (proposed as a context update for a person to approve, never written directly), an ADR (drafted through author-decision, proposed) or CHANGELOG.md (appended in Keep a Changelog style, never rewritten). Nothing goes to Garura's own or the global context; promotion is a person's act. With --uat and the person's words, records the UAT sign-off on the issue (who, when, what was checked, the QA verdict it rests on) only on an explicit yes. Asks once. Steps 7 and 10 of doneness. Use when someone types /learn-work, asks "what did we learn", "update the changelog" or "UAT is signed off".
user-invocable: true
argument-hint: "[--depth light|standard|deep] [#issue | --prs 17,18-20] [--uat \"<your sign-off and what you checked>\"]"
---
# /learn-work

Merged work leaves traces: findings, fixes, things set aside, choices made. This command turns them into rules the next
run follows, a changelog a user can read, and decision records, and it records the person's sign-off. What it must do
and never do is in `reference/ice.md`; how lessons are drafted is in the `author-lessons` skill. `<C>` is this command's
folder (`.claude/skills/learn-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's folder
(`.garura/project/issues/<n>/`; for a range, the first issue's) and `<W>` its working folder, `<I>/context/learn-work/`.
`<arch>`, `<specs>`, `<evidence>` and the other places are the paths `start` prints in `places`.

## Step 1: Start (S9)

1. **Scope.** The `#n` typed, else `--prs` (a list or range of pull request numbers), else the number in the branch name
   (`feature/<n>-...`). On the default branch with none of these, ask for the issue or the pull requests and stop.
2. **Start**, in one call (S12): `python3 <S>/run_check.py start --command learn-work --issue-dir <I> [--depth <the
   level typed>]`. It copies the practice pages to `<W>/pages/` and prints `stop`, `evidence` and, in `depth`, what it
   comes to. Not `ok`: tell the person its `plain` line and stop. `waiting`: show that page again.

## Step 2: Collect, by script (S1, S10, S11)

```
python3 <C>/scripts/collect_lessons_input.py (--issue <n> [--pr <p>] | --prs <list>) --issue-dir <I> --out <W>/lessons-input.json
```

`owed` in it lists each review finding a person accepted instead of fixing, and a quality guard that was off (S14). It
finds the issue's merged pull requests through the shared tracker client (falling back to the status files and run
records when the tracker cannot answer), and reads the merged commits, the tasks in the merge (`<specs>/todo.md`, through
the shared reader `_shared/tasks.py`), the verdict comments on each pull request and on the issue, what the person
approved, the issue's run records when they are kept, `<arch>/CONSTRAINTS.md` and the docs, and numbers every fact as evidence
(S1). A doc that names a changed file and was not changed after it is evidence too, marked stale or "can't tell" by
commit order, never called current when the order cannot be read (S10). Show each `problems` line to the person (a pull
request not merged, a merge commit not pulled, run records that are not kept). `empty: true`: tell the person its
`plain` sentence, close the run (Step 7) and stop (S11).

**The gatherer (S15).** Start the `context-gatherer` agent with the `gather` line that script prints and no other word, at `gather_effort`,
and wait for it: it adds the pages this work needs. Give `<W>/pages/` to each skill as `pages`, and read no other
context.

## Step 3: Draft the lessons (S2, S6)

Use the `author-lessons` skill with the issue, `pages`, `input: <W>/lessons-input.json` and `out: <W>/lessons.json`.
Then check it:

```
python3 <C>/scripts/lessons.py check --input <W>/lessons-input.json --lessons <W>/lessons.json > <W>/lessons-check.json
```

Hand every error back to the skill in fix mode until the check passes; at most two rounds, then drop the lessons still
failing and name them. Every lesson left is a rule with evidence (S2); an ADR lesson carries the brief `author-decision`
needs (S6).

## Step 4: The sign-off words (S7)

Only when the person typed `--uat "<words>"`. Who signs is the person running the command (`git config user.name`, or
the name they give). Try it without posting:

```
python3 <C>/scripts/record_uat.py --issue <n> --issue-dir <I> --words "<their words>" --by "<who>" [--checked "<what>"] --input <W>/lessons-input.json --dry-run
```

- `ok`: keep the comment it shows for Step 5. It lists what is still owed (S14) and, in `not_checked`, what QA did not
  check, such as the hidden tests at light (S7).
- `not-a-yes` ("sounds good", "whatever you think", a hedge or a "not"): never record it. It becomes a question in Step
  5: "Do you sign off the work? Say 'signed off' and what you checked."
- `nothing-checked`: ask what they tried. `verdict`: the QA verdict is not a pass (or there is none); ask whether they
  sign off despite it, naming the verdict, and say `/validate-work` or `/fix-work` comes first otherwise.

## Step 5: Ask once (S8)

Write every open question (the skill's, and the sign-off's) to `<I>/context/grounding-questions.md` first, by
`<W>/pages/standards/rules/user-questions.md`.

- **`stop` is `on`:** write the page by `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md`: what
  was learned and what their yes writes where; the lessons grouped by place, each as its rule; the changelog lines as
  they will appear; each ADR's decision; the UAT comment; what was left out; what is still owed, each finding with who
  accepted it and why, and what QA did not check, so they sign off knowing it (S7, S14); then every question at once,
  each with its proposed answer and what it rests on; and a link to the lessons with their evidence. Show it exactly as
  it is and wait (S13). Before they see it, run `python3 <S>/stop_page.py --command learn-work --issue-dir <I> --draft
  <W>/stop-draft.md` and show `<W>/stop.md`. Fold each correction in through the skill's fix mode, check again and show
  a new page. Only a plain yes goes on; "sounds good" or "whatever you think" is not one (S8). Record it: `python3
  <S>/run_check.py stop --command learn-work --issue-dir <I> --answer "<their words, as typed>"`.
- **`off`:** go on; the reply says the stop was skipped. The sign-off still needs the person's own explicit words (S7).

## Step 6: Write, each in its own way (S3, S4, S5, S6, S7)

1. **Context, as proposals (S3, S4).**
   `python3 <C>/scripts/lessons.py propose --input <W>/lessons-input.json --lessons <W>/lessons.json --run <W>/run.json --out <W>/proposed.json`
   It writes nothing while the stop is on and the recorded answer is no plain yes (S8).
   Each context lesson becomes one waiting context update in the issue's short-term context,
   with the run-record lines it rests on as sources. Never run the tool's `decide` or `apply`,
   never write a context file yourself, and never write to Garura's own context or the global
   context: the person approves each update, and promoting it is their act, later.
2. **Changelog (S5).**
   `python3 <C>/scripts/changelog.py add --file CHANGELOG.md --entries <W>/lessons.json > <W>/changelog.json`
   then `python3 <C>/scripts/changelog.py verify --file CHANGELOG.md > <W>/changelog-check.json`. Exit 1 on either: stop
   and name the line; never edit the changelog by hand to make it pass.
3. **ADRs (S6).** For each ADR lesson, use the `author-decision` skill with the issue and the lesson's brief
   (`decision`, `reasons`, `alternatives`, `affects`). It writes the record as proposed. Save the list of files to
   `<W>/adrs.json`. Never run `adr.py accept`; accepting is the person's act.
4. **UAT (S7).** When Step 4 gave an explicit yes, run the same `record_uat.py` line without `--dry-run` (with
   `--despite <verdict>` only when the person said so), and keep its answer in `<W>/uat.json`. It posts one comment on
   the issue through the shared tracker client.

## Step 7: Close the run (S9, S12)

What `evidence` says decides what is written:
- `off`: nothing.
- `summary`: `python3 <S>/run_check.py check --command learn-work --issue-dir <I> --summary "<at most 100 words: the
  lessons and where each went, what waits for the person, what is left open>"` writes the run record and checks the run.
  Not `ok`: do the step it names and run it again, else the run is **incomplete** and the reply says so.
- `full`: after each step `python3 <C>/scripts/lessons.py status --issue-dir <I> --step <step>`; with no `--uat`, `python3
  <S>/run_check.py skip --command learn-work --issue-dir <I> --step uat --why "no sign-off was given"`; and, by
  `_shared/keeping-records.md`, the record that this writes:
  `python3 <C>/scripts/lessons.py record --issue-dir <I> --time <YYYYMMDD-HHMM> --input <W>/lessons-input.json --lessons <W>/lessons.json --proposed <W>/proposed.json --changelog <W>/changelog.json [--adr <each ADR file>] [--uat <W>/uat.json] --stop <on|off> [--reply "<their words>"]`

On the issue's branch, commit `<evidence>`, the waiting context updates, `CHANGELOG.md` and the ADR files through the
`commit-files` skill (`docs(learn): lessons of #<n>`). On the default branch, leave them uncommitted and say so. Never
commit the status file or `<W>`.

Reply in plain words: what the work taught (the strongest lesson first), what waits for the person to approve (each
context update and ADR), what the changelog now says, whether the sign-off was recorded, what is still owed, and what
was left out. Paths and ids go after.

## Boundaries (S4)

- Never write, approve, apply or promote context; only propose it, in the issue's own folder.
- Never accept an ADR; never change or remove a line of the changelog.
- Never record a sign-off the person did not give in plain words.

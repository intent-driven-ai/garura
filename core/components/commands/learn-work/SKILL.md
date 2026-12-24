---
name: learn-work
description: After work merges, for one issue, a range of commits or merged pull requests, write down what it taught and record the person's acceptance. A script collects what happened - the merged commits with their whole messages (found with git, no pull request needed) and their tasks, the issue's questions, answers and corrections, review-work's and validate-work's verdicts when they can be read, fix-work runs, the "Seen, left alone" and "Left open" lists, the "To set up" items, docs that drifted from the code. Each lesson is drafted as a rule ("when X, do Y, because Z") that cites that evidence, and sorted into the project's context (written there by script on the person's yes, where every later issue finds it), an ADR (drafted after the yes, proposed) or CHANGELOG.md (appended in Keep a Changelog style, never rewritten). With --promote-to-phx it submits lessons already in the project's context to Phoenix context as drafts its reviewer accepts or refuses, only when they name no project, client or person; nothing is written into Phoenix context itself. With --uat and the person's words, records the UAT sign-off on the issue (who, when, what was checked, the QA verdict it rests on) only on an explicit yes. Asks once. Steps 7 and 10 of doneness. Use when someone types /learn-work, asks "what did we learn", "update the changelog", "send this lesson to Phoenix" or "UAT is signed off".
user-invocable: true
model: sonnet
argument-hint: "[<product>] [--depth light|standard|deep] [#issue] [--unfiled] [--commits <first>..<last> | --prs 17,18-20] [--uat \"<your sign-off and what you checked>\"] | --promote-to-phx [<page> ...]"
---
# /learn-work

This command holds the workflow: who does each step, where it stops for the person, and which script checks the result.
Merged work leaves traces; a script collects them, the lessons analyst turns them into rules, and scripts propose, append and
post. Read no lesson, record or page of the context yourself, write none, and judge none: what you need to know stands in what
the scripts print. Only you speak to the person, and the sign-off is theirs.

`<S>` below is `.claude/skills/_shared/`, `<C>` is `.claude/skills/learn-work/`, `<I>` the issue's folder (for a range, the
`issue_dir` that Step 1 prints), `<W>` its working folder, `<I>/context/learn-work/`, and `<arch>`, `<evidence>` and the other places are the
paths `python3 <S>/places.py --issue <n>` and `start` print.

**The loop.** A script that ends a step prints `next`. Do what it says, every time, until it says `go-on`:
- `start`: start the agent it names with the `prompt` line it prints and no other word, on the `model` and at the `effort` it
  prints (the Agent tool's `model` and `effort`; S16). Always start a new one; never a fork. When the agent ends, run
  `python3 <S>/handoff.py next --command learn-work --issue-dir <I>`.
- `stop`: tell the person `plain`, and stop.

## Step 1: Scope, and what happened (S1, S10, S11, S14)

1. **Scope.** With `--promote-to-phx`, go to the section of that name and do nothing else. Else
   `--commits` (the first and the last commit, both included) or `--prs` (a list or range of pull request numbers), with
   the `#n` typed beside it, else the `#n` alone, else the number in the branch name (`feature/<n>-...`). On the
   default branch with none of these, ask for the issue or the commits and stop.
2. **Collect, by script:** `python3 <C>/scripts/collect_lessons_input.py [--issue <n>] [--pr <p>] [--commits <first>..<last> |
   --prs <list>] [--unfiled, when typed]`. It writes `<W>/lessons-input.json` and prints `issue_dir`, the `<I>` of this run: the issue typed, else the
   newest issue of the range. It needs no pull request, and numbers every fact as evidence (S1): each merged commit with its
   whole message, the tasks, the questions, answers and corrections kept for the issue, the notes of work
   done by hand, with `--unfiled` those kept before the work had an issue number, the verdicts when they can be read,
   what the person approved, the run records when they are kept, the docs that drifted (S10), and in `owed` each finding a
   person accepted instead of fixing and a quality guard that was off (S14). Not `ok`: tell the person its `plain` and stop.
   Show the person `read` and each `problems` line.

## Step 2: Start (S9, S12)

`python3 <S>/run_check.py start --command learn-work --issue-dir <I> [--product <the product typed first>] [--depth <the level
typed>]`. It prints `product` (the one typed, else the issue's, else the only one), `stop`, `evidence`, in `depth` what the
settings come to (say that line), and the line that starts the lessons analyst. Not `ok`: tell the person
its `plain` line and stop. When the collection said `empty: true`, start nobody: tell the person its `plain` sentence, close the
run (Step 7) and stop (S11).

## Step 3: The lessons analyst drafts the lessons (S2, S6, S15, S16)

Follow the loop from the line start printed. The lessons analyst asks the context for what its role must know, drafts each
lesson as a rule with its evidence (S2), sorts it into the context, a decision record or the changelog, gives a decision record
its brief (S6), runs the lessons' check and hands its work in. `handoff.py next` runs that check each time; every problem goes
to one new lessons analyst, once in a run, and when it still fails the loop says `stop` with what fails (S16).

## Step 4: The sign-off words (S7)

Only when the person typed `--uat "<words>"`. Who signs is the person running the command (`git config user.name`, or the name
they give). Try it without posting:

```
python3 <C>/scripts/record_uat.py --issue <n> --issue-dir <I> --words "<their words>" --by "<who>" [--checked "<what>"] --input <W>/lessons-input.json --dry-run > <W>/uat-try.json
```

- `ok`: the comment goes on the page. It lists what is still owed (S14) and, in `not_checked`, what QA did not check, such as
  the hidden tests at light (S7).
- `not-a-yes` ("sounds good", "whatever you think", a hedge or a "not"): never record it; the page asks for their words.
- `nothing-checked`: ask what they tried, by `_shared/asking-a-person.md`. `verdict`: the QA verdict is not a pass (or there is none); ask whether they sign
  off despite it, naming the verdict, and say `/validate-work` or `/fix-work` comes first otherwise.

## Step 5: One page, then ask once (S8, S13, S14)

`python3 <S>/handoff.py page --command learn-work --issue-dir <I>`, by the setting `human.learn-work`:

- **`on`:** a script makes the one page of at most 600 words, `<W>/stop.md`, checked as `python3 <S>/stop_page.py --command
  learn-work` checks it, and says `ask` (S13). The page holds what the yes writes where (each context lesson to the
  project's context, naming the page it changes), the lessons by place, each as its
  rule, the sign-off as it would be posted, what is still owed and what QA did not check (S7, S14), every open question with
  its proposed answer, and links to the lessons and the evidence. Your reply is `show`, exactly as it is. Then wait.
- **`off`:** nobody is asked; the reply says the stop was skipped. The sign-off still needs the person's own words (S7).

Only a plain yes goes on; "sounds good" or "whatever you think" is not one (S8). On a plain yes: `python3 <S>/run_check.py stop
--command learn-work --issue-dir <I> --answer "<their words, as typed>"`. Not `ok`: do what `plain` says. When they want a
lesson changed: `python3 <S>/handoff.py fix --command learn-work --issue-dir <I> --say "<their words, as typed>"`, the loop,
and this step again.

## Step 6: Write, each in its own way (S3, S4, S5, S6, S7)

1. **Context, on the yes (S3, S4).** `python3 <C>/scripts/lessons.py propose --input <W>/lessons-input.json --lessons
   <W>/lessons.json --run <W>/run.json --out <W>/proposed.json`. It writes nothing while the stop is on and the recorded
   answer is no plain yes (S8). On that yes it writes each context lesson to the project's context, on its shelf or
   over the page it supersedes, where every later issue finds it, and lists each page in `written` (S3); with
   the stop off nobody said yes, so each only waits as a context update. Never write a context file yourself; nothing
   goes to Phoenix context or Garura's own (S4). A `failed` line: tell the person what it says, and go on.
2. **Changelog (S5).** `python3 <C>/scripts/changelog.py add --file CHANGELOG.md --entries <W>/lessons.json >
   <W>/changelog.json`, then `python3 <C>/scripts/changelog.py verify --file CHANGELOG.md > <W>/changelog-check.json`. Exit 1
   on either: stop and name the line; never edit the changelog by hand to make it pass.
3. **ADRs (S6).** `python3 <C>/scripts/lessons.py decisions --issue-dir <I>`, and the loop: a new lessons analyst drafts each
   decision record as proposed. Then run the same line again: it lists the records in `<W>/adrs.json` and says `go-on`.
   Never accept a record; accepting is the person's act.
4. **UAT (S7).** When Step 4 gave an explicit yes, run the same `record_uat.py` line without `--dry-run` and the redirect
   (with `--despite <verdict>` only when the person said so), `> <W>/uat.json`. It posts one comment on the issue.

## Step 7: Close the run (S9, S12)

What `evidence` says decides what is written:
- `off`: nothing.
- `summary`: `python3 <S>/run_check.py check --command learn-work --issue-dir <I> --summary "<at most 100 words: the lessons
  and where each went, what waits for the person, what is left open>"` writes the run record and checks the run. Not `ok`:
  do the step it names and run it again, else the run is **incomplete** and the reply says so.
- `full`: after each step `python3 <C>/scripts/lessons.py status --issue-dir <I> --step <step>`; with no `--uat`, `python3
  <S>/run_check.py skip --command learn-work --issue-dir <I> --step uat --why "no sign-off was given"`; and, by
  `_shared/keeping-records.md`, the record that this writes:
  `python3 <C>/scripts/lessons.py record --issue-dir <I> --time <YYYYMMDD-HHMM> --input <W>/lessons-input.json --lessons <W>/lessons.json --proposed <W>/proposed.json --changelog <W>/changelog.json [--adr <each ADR file>] [--uat <W>/uat.json] --stop <on|off> [--reply "<their words>"]`

On the issue's branch, `git add` `<evidence>`, the pages the yes wrote (`written`), the context updates, `CHANGELOG.md` and
the ADR files by name, and `git commit -m "docs(learn): lessons of #<n>"`. On the default branch, leave them uncommitted
and say so. Never commit the status file or `<W>`.

Reply in plain words: what the work taught (the strongest lesson first), which lessons the project's context now holds, what
waits for the person (each ADR, and each context update when the stop was off), what the changelog now says, whether the
sign-off was recorded, what is still owed, and what was left out. Paths and ids go after.

## With --promote-to-phx: submit lessons to Phoenix context (S17, S18)

1. `python3 <C>/scripts/lessons.py to-phoenix [--page <each page the person named>]`. It lists the lessons of the project's
   context, each as the rule it would be submitted as, with every name of the project, a client or a person it holds
   (S18). None: say so and stop. Show each rule and its problems, and ask once which go; a lesson with a problem cannot
   go until a person rewords its page.
2. Only on a plain yes: the same line with `--by "<who>" --reply "<their words, as typed>"` (and `--page` for the ones
   they named). The script drafts each and hands it to Phoenix context's reviewer, who accepts or refuses it (S17).
   Reply with what was submitted and its link, and what was refused and why. Nothing is written into Phoenix context.

## Boundaries (S4)

- Never write context yourself; the script writes a lesson to the project's context only on the person's yes.
- Never write to Phoenix context; `--promote-to-phx` only submits, for its reviewer to decide.
- Never accept an ADR; never change or remove a line of the changelog.
- Never record a sign-off the person did not give in plain words.
- Never do an agent's work when it fails: start it again, or say what failed.

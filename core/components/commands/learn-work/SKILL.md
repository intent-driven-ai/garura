---
name: learn-work
description: After work merges, for one issue, a range of commits or merged pull requests, bring what the project knows up to date with what was built, and record the person's acceptance. A sub-agent collects what happened (the merged commits and the files they changed, found with git, the tasks, the issue's questions, answers, corrections and notes, the verdicts, the fix-work runs, docs that drifted) and drafts the lessons, each a rule ("when X, do Y, because Z") that cites that evidence. The context then says which are worth learning and why - new, out of date, already said, seen on one issue only, or no lesson - and the product manager sub-agent says which pages of the product model are wrong or missing. On one yes, lessons go to the project's context (standards, design, domain knowledge, work intelligence, templates), the product manager changes the model, and hard-to-undo choices become proposed decision records. When nothing is worth learning it says why and closes. With --promote-to-phx it submits lessons already in the project's context to Phoenix context as drafts its reviewer accepts or refuses, only when they name no project, client or person. With --uat and the person's words, records the UAT sign-off on the issue (who, when, what was checked, the QA verdict it rests on) only on an explicit yes. Asks once. Steps 7 and 10 of doneness. Use when someone types /learn-work, asks "what did we learn", "is the product model still right", "send this lesson to Phoenix" or "UAT is signed off".
user-invocable: true
model: sonnet
argument-hint: "[<product>] [--depth light|standard|deep] [#issue] [--unfiled] [--commits <first>..<last> | --prs 17,18-20] [--uat \"<your sign-off and what you checked>\"] | --promote-to-phx [<page> ...]"
---
# /learn-work

This command holds the workflow: who does each step, where it stops for the person, and which script checks the result. Sub-agents do the
work, and it never runs another command. The lessons analyst collects and drafts; the context and the product manager decide what is worth
learning; the person says yes. Read no lesson, record or page yourself, write none, and judge none: what you need to know stands in what
the scripts print. Only you speak to the person, and the sign-off is theirs.

`<S>` below is `.claude/skills/_shared/`, `<C>` is `.claude/skills/learn-work/`, `<I>` the issue's folder (for a range, the
`issue_dir` that Step 1 prints), `<W>` its working folder, `<I>/context/learn-work/`, and `<arch>`, `<evidence>` and the other places are the
paths `python3 <S>/places.py --issue <n>` and `start` print.

**The loop.** A script that ends a step prints `next`. Do what it says, every time, until it says `go-on`:
- `start`: start the agent it names with the `prompt` line it prints and no other word, on the `model` and at the `effort` it
  prints (the Agent tool's `model` and `effort`; S16). Always start a new one; never a fork. When the agent ends, run
  `python3 <S>/handoff.py next --command learn-work --issue-dir <I> --role <the agent>`, and then the line of this step again, when it is one of `lessons.py`.
- `stop`: tell the person `plain`, and stop.

## Step 1: Scope (S1)

With `--promote-to-phx`, go to the section of that name and do nothing else. Else `--commits` (the first and the last commit, both
included) or `--prs` (a list or range of pull request numbers), with the issue typed beside it (#12, or a key such as PAY-123), else the issue alone, else the one in the
branch name (`feature/<n>-...`). On the default branch with none of these, ask for the issue or the commits and stop. Then
`python3 <C>/scripts/collect_lessons_input.py --scope [--issue <n>] [--pr <p>] [--commits <first>..<last> | --prs <list>] [--unfiled, when
typed]`. It prints `issue_dir`, the `<I>` of this run: the issue typed, else the newest issue of the range. Not `ok`: say its `plain` line and stop.

## Step 2: Start (S9, S12, S13)

`python3 <S>/run_check.py start --command learn-work --issue-dir <I> [--product <the product typed first>] [--depth <the level
typed>]`. It prints `product` (the one typed, else the issue's, else the only one), `stop`, `evidence`, in `depth` what the
settings come to (say that line), and the line that starts the lessons analyst. Not `ok`: tell the person its `plain` line and stop. When it prints `look`, an earlier run ended after its lessons were drafted: run
`python3 <S>/handoff.py next --command learn-work --issue-dir <I>` and follow the loop; at `go-on`, go to Step 4 and then to the page, and start no new
lessons analyst (S13). When it prints `repositories`, read
`<S>/code-apart.md` first: the code is in repositories of its own, and what landed in each comes from the issue's record (S22).

## Step 3: The lessons analyst collects and drafts (S1, S2, S5, S10, S11, S14, S15, S16)

Follow the loop from the line start printed. The lessons analyst runs the collecting script, which numbers every fact: the commits, the files
they changed, the issue's notes and verdicts, the docs that drifted (S10) and what is still owed (S14). It drafts each lesson as a rule with
its evidence and what the next builder here gets wrong without it, and accounts for each of the five kinds (S2). A run brings at
most 7 lessons, and names what it found beyond them. It drafts a choice that is
hard to undo as a decision record's brief, and says what the product now does differently. `handoff.py next` runs the lessons' check each time, which refuses a line for the release notes (S5); every problem goes to one new lessons analyst, once in a
run, and when it still fails the loop says `stop` with what fails (S16).

## Step 4: What is worth learning (S11, S19, S20, S21)

`python3 <C>/scripts/lessons.py judge --issue-dir <I>`, and the loop. It asks the context about each lesson (S19), and starts a product
manager when the product now does something its model may not say (S20). Say its `plain` line. With `nothing: true` nobody is asked anything:
`plain` holds every reason, also that there was nothing to learn from (S11). With no `--uat`, go to Step 8 (S21).

## Step 5: The sign-off words (S7)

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

## Step 6: One page, then ask once (S8, S13, S14)

With `nothing: true`, skip this step. `python3 <S>/handoff.py page --command learn-work --issue-dir <I>`, by the setting `human.learn-work`:

- **`on`:** a script makes the one page, `<W>/stop.md`, checked as `python3 <S>/stop_page.py --command
  learn-work` checks it, and says `ask` (S13): what the yes writes where, of each lesson its kind, what to do and what
  goes wrong without it, what is not learned and why, how many changed files were read whole, in part and only named, the sign-off as it would be posted, what is still owed and what QA did not check (S7, S14), every open question with its proposed answer, and links. Your reply is `show`,
  exactly as it is. Then wait. Not `ok`: say its `plain` line and stop.
- **`off`:** nobody is asked, because the project learns without asking; the reply says so. The sign-off still needs the person's own words (S7).

Only a plain yes goes on, also with words that only repeat it ("yes, write all of it"); "yes, but ...", "yes, all except L3", "sounds good" or
"whatever you think" is none (S8). On a plain yes: `python3 <S>/run_check.py stop
--command learn-work --issue-dir <I> --answer "<their words, as typed>"`. Not `ok`: do what `plain` says. When they want a
lesson changed: `python3 <S>/handoff.py fix --command learn-work --issue-dir <I> --say "<their words, as typed>"`, the loop, Step 4
and this step again. When they want none of it: do what `reference/turned-down.md`
says, in place of all that (S21).

## Step 7: Write, each in its own way (S3, S4, S6, S7, S20)

1. **Context (S3, S4).** `python3 <C>/scripts/lessons.py write --issue-dir <I>`. It writes nothing while the stop is on and the recorded
   answer is no plain yes (S8). The context puts each lesson on its shelf, or in the place of the section that was outdated, where every later issue
   finds it, and `written` lists the pages. Never write a context file yourself; nothing goes to Phoenix context or Garura's own (S4). A
   `failed` line: tell the person what it says, and go on.
2. **Decision records (S6).** `python3 <C>/scripts/lessons.py decisions --issue-dir <I>`, and the loop: a new lessons analyst drafts each
   as proposed. Never accept a record; accepting is the person's act.
   Each of these three writes only what the page showed: when something changed after the yes it says so, and Step 6 comes again.
3. **The product model (S20).** `python3 <C>/scripts/lessons.py model --issue-dir <I>`, and the loop: a new product manager changes the pages the
   person approved, and the model's own check runs. Never change a page of the model yourself.
4. **UAT (S7).** When Step 5 gave an explicit yes, run the same `record_uat.py` line without `--dry-run` and the redirect
   (with `--despite <verdict>` only when the person said so), `> <W>/uat.json`. It posts one comment on the issue;
   when it answers with `waits`, follow `_shared/sending-to-the-tracker.md`.

## Step 8: Close the run (S9, S12)

What `evidence` says decides what is written:
- `off`: nothing.
- `summary`: `python3 <S>/run_check.py check --command learn-work --issue-dir <I> --summary "<what was learned
  and where it went, or why nothing was, what waits for the person, what is left open>"` writes the run record and checks the run. Not `ok`:
  do the step it names and run it again, else the run is **incomplete** and the reply says so.
- `full`: after each step `python3 <C>/scripts/lessons.py status --issue-dir <I> --step <step>`; with no `--uat`, `python3
  <S>/run_check.py skip --command learn-work --issue-dir <I> --step uat --why "no sign-off was given"`; and, by
  `_shared/keeping-records.md`, the record that this writes:
  `python3 <C>/scripts/lessons.py record --issue-dir <I> --time <YYYYMMDD-HHMM> [--adr <each ADR file>] [--uat <W>/uat.json] --stop <on|off> [--reply "<their words>"]`

On the issue's branch, `git add` `<evidence>`, `<I>/context/seen-once.json` when it is there, the pages that were `written`, the pages of the
model that were `changed`, the context updates and the ADR files by name, and `git commit -m "docs(learn): lessons of <named>"` (`of this work` when `start` printed no `named`). On the default
branch, leave them uncommitted and say so. Never commit the status file or `<W>`.

Reply in plain words: what the project knows now that it did not (the strongest lesson first), which pages of the product model changed, what
was not learned and why, what waits for the person (each ADR), whether the sign-off was recorded, and what is still owed. Paths and ids go after.

## With --promote-to-phx: submit lessons to Phoenix context (S17, S18)

1. `python3 <C>/scripts/lessons.py to-phoenix [--page <each page the person named>]`. It lists the lessons of the project's
   context, each as the rule it would be submitted as, with every name of the project, a client or a person it holds
   (S18). None: say so and stop. Show each rule and its problems, and ask once which go; a lesson with a problem cannot
   go until a person rewords its page.
2. Only on a plain yes: the same line with `--by "<who>" --reply "<their words, as typed>"` (and `--page` for the ones
   they named). The script drafts each and hands it to Phoenix context's reviewer, who accepts or refuses it (S17).
   Reply with what was submitted and its link, and what was refused and why. Nothing is written into Phoenix context.

## Boundaries (S4)

- Never write context or the product model yourself, and never decide what is worth learning: the context and the product manager do.
- Never run another command, and never write to the changelog.
- Never write to Phoenix context; `--promote-to-phx` only submits, for its reviewer to decide.
- Never accept an ADR.
- Never record a sign-off the person did not give in plain words.
- Never do an agent's work when it fails: start it again, or say what failed.

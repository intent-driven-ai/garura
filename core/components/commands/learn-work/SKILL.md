---
name: learn-work
description: After work merges, for one issue, or a range of issues, commits or merged pull requests, teach the project's context what the work showed, and record the person's acceptance. The tech lead, as a sub-agent, reads the commits of the work, then the short-term context of its issues, then what the project's context says already, and drafts only what is missing there - a standard, a practice, a design, the meaning of a word, a template or an architecture decision, each a rule ("when X, do Y, because Z") that cites its evidence and holds the code to follow. The context then says of each whether it is worth learning and in which of the six categories it belongs. The person reads of each the learning, why it is this kind and why the project should learn it. On one yes, lessons go to the project's context, and hard-to-undo choices become proposed decision records. It leaves the product model alone. When there is nothing to learn it says so and closes. One lesson that is known already, or that nobody can judge, stops no other. With --promote-to-phx it submits lessons already in the project's context to Phoenix context as drafts its reviewer accepts or refuses, only when they name no project, client or person. With --uat and the person's words, records the UAT sign-off on the issue (who, when, what was checked, the QA verdict it rests on) only on an explicit yes. Asks once. Anyone may type it. Steps 7 and 10 of doneness. Use when someone types /learn-work, asks "what did we learn", "send this lesson to Phoenix" or "UAT is signed off".
user-invocable: true
model: sonnet
argument-hint: "[<product>] [--depth light|standard|deep] [#issue | --issues 12-15,18 | --commits <first>..<last> | --prs 17,18-20] [--unfiled] [--uat \"<your sign-off and what you checked>\"] | --promote-to-phx [<page> ...]"
---
# /learn-work

This command holds the workflow: who does each step, where it stops for the person, and which script checks the result. Sub-agents do the
work, and it never runs another command. The tech lead finds the lessons and drafts them; the context says which are worth learning; the
person says yes. Read no lesson, record or page yourself, write none, and judge none: what you need to know stands in what
the scripts print. Only you speak to the person, and the sign-off is theirs.

`<S>` below is `.claude/skills/_shared/`, `<C>` is `.claude/skills/learn-work/`, `<I>` the issue's folder (for a range, the
`issue_dir` that Step 1 prints), `<W>` its working folder, `<I>/context/learn-work/`, and `<arch>`, `<evidence>` and the other places are the
paths `python3 <S>/places.py --issue <n>` and `start` print.

**The loop.** A script that ends a step prints `next`. Do what it says, every time, until it says `go-on`:
- `start`: start the agent it names with the `prompt` line it prints and no other word, on the `model` and at the `effort` it
  prints (the Agent tool's `model` and `effort`). Always start a new one; never a fork. When the agent ends, run
  `python3 <S>/handoff.py next --command learn-work --issue-dir <I> --role <the agent>`, and then the line of this step again, when it is one of `lessons.py`.
- `stop`: tell the person `plain`, and stop.

## Step 1: Scope

With `--promote-to-phx`, go to the section of that name and do nothing else. Else `--commits` (the first and the last commit, both
included), `--prs` (a list or range of pull request numbers) or `--issues` (a list or range of issues: 12-15,18 or PAY-7..PAY-9), with the issue typed beside it (#12, or a key such as PAY-123), else the issue alone, else the one in the
branch name (`feature/<n>-...`). On the default branch with none of these, ask for the issue, the issues or the commits and stop. Then
`python3 <C>/scripts/collect_lessons_input.py --scope [--issue <n>] [--pr <p>] [--commits <first>..<last> | --prs <list> | --issues <list>] [--unfiled, when
typed]`. It prints `issue_dir`, the `<I>` of this run: the issue typed, else the newest issue of the range. Not `ok`: say its `plain` line and stop.

## Step 2: Start

`python3 <S>/run_check.py start --command learn-work --issue-dir <I> [--product <the product typed first>] [--depth <the level
typed>]`. It prints `product` (the one typed, else the issue's, else the only one), `stop`, `evidence`, in `depth` what the
settings come to (say that line), and the line that starts the tech lead. Not `ok`: tell the person its `plain` line and stop. When it prints `look`, an earlier run ended after its lessons were drafted: run
`python3 <S>/handoff.py next --command learn-work --issue-dir <I>` and follow the loop; at `go-on`, go to Step 4 and then to the page, and start no new
tech lead. When it prints `repositories`, read
`<S>/code-apart.md` first: the code is in repositories of its own, and what landed in each comes from the issue's record.

## Step 3: The tech lead finds what is missing, and drafts it (S1, S2)

Follow the loop from the line start printed. The tech lead runs the collecting script, which numbers every fact, and reads in this order: the
commits of the work and the files they changed, the short-term context of its issues, and what the project's context says already about each
part that changed. It drafts only what is missing there, each lesson as a rule with its evidence, the code of this project to follow, and three
points for the person: the learning, why it is this kind and why the project should learn it. It accounts for each of the six categories. A run
brings at most 7 lessons, and names what it found beyond them. A choice that is hard to undo becomes a decision record's brief. When the
project knows it all already, it drafts none, and that is a good result (S2). `handoff.py next` runs the lessons' check each time; every
problem goes to one new tech lead, once in a run, and when it still fails the loop says `stop` with what fails.

## Step 4: What is worth learning, and in which category (S1, S2)

`python3 <C>/scripts/lessons.py judge --issue-dir <I>`, and the loop. It asks the context about each lesson, which compares it with what
the project holds, its decision records and written standards too, and moves one that stands in the wrong category. Say its `plain` line; it
names a lesson that nobody could judge, and the others go on. It stops only when none could be judged. With `nothing: true` nobody is asked
anything: `plain` says that there is nothing to learn, and why (S2). With no `--uat`, go to Step 8.

## Step 5: The sign-off words

Only when the person typed `--uat "<words>"`. Who signs is the person running the command (`git config user.name`, or the name
they give). Try it without posting:

```
python3 <C>/scripts/record_uat.py --issue <n> --issue-dir <I> --words "<their words>" --by "<who>" [--checked "<what>"] --input <W>/lessons-input.json --dry-run > <W>/uat-try.json
```

- `ok`: the comment goes on the page. It lists what is still owed and, in `not_checked`, what QA did not check, such as
  the hidden tests at light.
- `not-a-yes` ("sounds good", "whatever you think", a hedge or a "not"): never record it; the page asks for their words.
- `nothing-checked`: ask what they tried, by `_shared/asking-a-person.md`. `verdict`: the QA verdict is not a pass (or there is none); ask whether they sign
  off despite it, naming the verdict, and say `/validate-work` or `/fix-work` comes first otherwise.

## Step 6: One page, then ask once

With `nothing: true`, skip this step. `python3 <S>/handoff.py page --command learn-work --issue-dir <I>`. It checks the lessons again first:
when it says `start`, tell the person its `plain` line, follow the loop, and then do Step 4 and this step again; at `stop`, the loop. Else, by the setting `human.learn-work`:

- **`on`:** a script makes the one page, `<W>/stop.md`, checked as `python3 <S>/stop_page.py --command
  learn-work` checks it, and says `ask`: each lesson under its learning as the heading, with why it is
  this kind and why the project should learn it; where each is written, with a link to its whole text and code; what is not learned and why, how many changed files were read whole, in part and only named, the sign-off as it would be posted, what is still owed and what QA did not check, every open question with its proposed answer, and links. Your reply is `show`,
  exactly as it is. Then wait. Not `ok`: say its `plain` line and stop.
- **`off`:** nobody is asked, because the project learns without asking; the reply says so. The sign-off still needs the person's own words.

Only a plain yes goes on, also with words that only repeat it ("yes, write all of it"); "yes, but ...", "yes, all except L3", "sounds good" or
"whatever you think" is none. On a plain yes: `python3 <S>/run_check.py stop
--command learn-work --issue-dir <I> --answer "<their words, as typed>"`. Not `ok`: do what `plain` says. When they want a
lesson changed: `python3 <S>/handoff.py fix --command learn-work --issue-dir <I> --say "<their words, as typed>"`, the loop, Step 4
and this step again. When they want none of it: do what `reference/turned-down.md`
says, in place of all that.

## Step 7: Write, each in its own way

1. **Context.** `python3 <C>/scripts/lessons.py write --issue-dir <I>`. It writes nothing while the stop is on and the recorded
   answer is no plain yes. The context puts each lesson on the shelf of its category, or in the place of the section that was outdated, where every later issue
   finds it, and `written` lists the pages. Never write a context file yourself; nothing goes to Phoenix context or Garura's own. A
   `failed` line: tell the person what it says, and go on.
2. **Decision records.** `python3 <C>/scripts/lessons.py decisions --issue-dir <I>`, and the loop: a new tech lead drafts each
   as proposed. Never accept a record; accepting is the person's act.
   Each of these two writes only what the page showed: when something changed after the yes it says so, and Step 6 comes again.
3. **UAT.** When Step 5 gave an explicit yes, run the same `record_uat.py` line without `--dry-run` and the redirect
   (with `--despite <verdict>` only when the person said so), `> <W>/uat.json`. It posts one comment on the issue;
   when it answers with `waits`, follow `_shared/sending-to-the-tracker.md`.

## Step 8: Close the run

First, at every value of `evidence`, `python3 <C>/scripts/lessons.py mark --issue-dir <I>`. When the run has finished it leaves the mark of
/learn-work, `learned.json`, in the folder of each issue it learned from (S3): `marked` lists the files, and `plain` says who got one and
why another did not. Say that. Then what `evidence` says decides what is written:
- `off`: nothing more.
- `summary`: `python3 <S>/run_check.py check --command learn-work --issue-dir <I> --summary "<what was learned
  and where it went, or why nothing was, what waits for the person, what is left open>"` writes the run record and checks the run. Not `ok`:
  do the step it names and run it again, else the run is **incomplete** and the reply says so.
- `full`: after each step `python3 <C>/scripts/lessons.py status --issue-dir <I> --step <step>`; with no `--uat`, `python3
  <S>/run_check.py skip --command learn-work --issue-dir <I> --step uat --why "no sign-off was given"`; and, by
  `_shared/keeping-records.md`, the record that this writes:
  `python3 <C>/scripts/lessons.py record --issue-dir <I> --time <YYYYMMDD-HHMM> [--adr <each ADR file>] [--uat <W>/uat.json] --stop <on|off> [--reply "<their words>"]`

On the issue's branch, `git add` `<evidence>`, the files in `marked`, the pages that were `written`, the context updates and the ADR files by name, and `git commit -m "docs(learn): lessons of <named>"` (`of this work` when `start` printed no `named`). On the default
branch, leave them uncommitted and say so, and that the issues stand in Drift until the mark has landed with the lessons. Never commit the status file or `<W>`.

Reply in plain words: what the project knows now that it did not (the strongest lesson first), what
was not learned and why, which lesson nobody could judge, what waits for the person (each ADR), whether the sign-off was recorded, and what is still owed. Paths and ids go after.

## With --promote-to-phx: submit lessons to Phoenix context

1. `python3 <C>/scripts/lessons.py to-phoenix [--page <each page the person named>]`. It lists the lessons of the project's
   context, each as the rule it would be submitted as, with every name of the project, a client or a person it holds. None: say so and stop. Show each rule and its problems, and ask once which go; a lesson with a problem cannot
   go until a person rewords its page.
2. Only on a plain yes: the same line with `--by "<who>" --reply "<their words, as typed>"` (and `--page` for the ones
   they named). The script drafts each and hands it to Phoenix context's reviewer, who accepts or refuses it.
   Reply with what was submitted and its link, and what was refused and why. Nothing is written into Phoenix context.

## Boundaries

- Never write context yourself, and never decide what is worth learning: the context does. Never write the product model, and start nobody who does.
- Never run another command, and never write to the changelog.
- Never write to Phoenix context; `--promote-to-phx` only submits, for its reviewer to decide.
- Never accept an ADR.
- Never record a sign-off the person did not give in plain words.
- Never do an agent's work when it fails: start it again, or say what failed.

---
name: validate-work
description: QA the built work of an issue, on its branch or after it merged, through lenses - functional (the hidden eval that shape-work wrote, run by a script with no agent and no score; it passes only when every scenario passes, a step outside the step library fails, an untestable scenario is listed and never counted as a pass), performance (web pages, API responses, start-up and setup, batch jobs, each measured with the tools CONSTRAINTS.md names against its numbers), accessibility (WCAG 2.2 AA, skipped when the product has no screen) and security. --lens picks lenses; by default it runs functional plus every lens CONSTRAINTS.md enforces. A lens with no number or no tool is skipped with its reason, never invented. The auditors work at once in fresh contexts, each asking the context for what its role must know, and never see each other's findings or the eval. Gives one verdict per lens and overall, posts it as one comment on the pull request or the issue, and points each failure to /fix-work. Step 9 of doneness, QA tested. Changes no code. Use when someone types /validate-work, asks to "QA this", "test the build" or "check performance, accessibility or security".
user-invocable: true
model: sonnet
argument-hint: "[<product>] [--depth light|standard|deep] [#issue] [--lens functional,performance,accessibility,security] [--address <running address>] | --not-a-problem \"<the finding>\" --reason \"<why>\""
---
# /validate-work

The builder never saw the hidden eval; a script runs it here, and auditors who never saw the build check speed,
accessibility and security against the numbers the project set. This command holds the workflow: which script runs,
which agent starts, where it stops for the person. The auditors and the test engineer do the work of their roles, each
asking the context for what it must know; scripts do the rest, and the verdict is decided by script. Read no page of the
design, the product, the code or the context yourself, and judge nothing. What it must do and never do is in
`reference/ice.md`. With `--not-a-problem`, go to "A false alarm" at the end.

`<C>` is this command's folder (`.claude/skills/validate-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's
folder and `<W>` its working folder, `<I>/context/validate-work/`. `<product>`, `<arch>`, `<evidence>` and the other
places are the paths `start` prints in `places`.

## Step 1: Start (S12, S13, S14)

1. **Issue.** The `#n` typed, else the number in the branch name (`feature/<n>-...`), else `_unfiled`. On the default
   branch (merged work) the person must type `#n`; ask for it when they did not.
2. **Start**, in one call: `python3 <S>/run_check.py start --command validate-work [--issue <n>] [--product <the product
   typed first>] [--depth <the level typed>]`. It takes the product typed, else the issue's, else the only one, and prints
   it as `product`, the issue's folder as `issue_dir`, `stop`, `models` (the auditors run on `reviewer`) and the
   settings, and in `depth` what they come to: work by these and never decide one yourself. Not `ok`: tell the person
   its `plain` line and stop.
3. **Nothing changes (S13).** Run `git rev-parse HEAD` and `git status --porcelain -- . ':!.garura/project/issues'` and
   keep both answers for Step 7. Nothing in this run edits code, tests, the eval, `<product>`, `<ux>` or `<arch>`.

## Step 2: Plan the lenses (S4, S5, S6, S11)

```
python3 <C>/scripts/lens_plan.py --issue-dir <I> [--lens <the lenses typed>] [--address <address>] --depth-file <W>/depth.json --out <W>/lens-plan.json
```

With no `--lens`, the plan holds functional plus every lens the quality bar enforces (S4); a lens with nothing usable is
skipped with its reason (S5, S11); accessibility is skipped for a product with no screen (S6), and functional when
`checks.hidden-tests` is `off` (S16). The plan always holds `own-tests` beside any other lens (S18). Exit 2 (an unknown
lens): say which lenses exist and stop.

## Step 3: The functional lens, by script (S1, S2, S3, S13, S17)

Only this lens reads the eval. No agent runs it and nothing in it is scored.

1. **The names.** `python3 <C>/scripts/run_eval.py names --eval <evidence>/eval --out <W>/names-asked.json` lists each
   `[name]` with what it stands for, and no step. A new `test-engineer` maps them to the values the build gives: write
   its brief, `python3 <S>/agent_brief.py --agent test-engineer --job names --run <W> --input "the names the checks
   use"=<W>/names-asked.json --input "the design"=<arch>/DESIGN.md --say "Write the names to <W>/names.yaml."`, and start
   it with the `prompt` line it prints and no other word, at the `effort` it prints. It never sees the eval. A name it
   leaves out fails its steps (S2); never add a value yourself.
2. **Run.** `python3 <C>/scripts/run_eval.py run --eval <evidence>/eval --issue-dir <I> --project . --names
   <W>/names.yaml --depth-file <W>/depth.json --out <W>/eval-result.json`. The script finds the step library itself:
   the copy kept beside the eval, else the one the context holds. With `checks.hidden-tests` on `must-never` only
   those scenarios run, and the verdict says so (S16). Each scenario runs on a fresh copy of the project (S13). A step
   outside the library fails its scenario and is never done another way (S2). Untestable scenarios are listed and
   never counted as a pass (S3). The lens passes only when every scenario passes (S1).

**The project's own tests (S18).** When the plan runs `own-tests`: `python3 <C>/scripts/own_tests.py --plan
<W>/lens-plan.json --out <W>/own-tests.json`. A failing suite fails the whole verdict. Say "the project's own tests, n
passed" everywhere, never that a hidden check passed.

## Step 4: The auditors, at once (S7, S11, S17)

Start one new agent for each other lens the plan runs, all in one message, on `models.reviewer`, and wait for all
before Step 5. None reads another's answer, and none is ever woken again:

| Lens | Agent | Say in its brief |
|---|---|---|
| performance | `performance-auditor` | the address when given |
| accessibility | `accessibility-auditor` | the mode (deep or quick) and the address |
| security | `security-auditor` | the mode (code or running product) and the address |

Write each brief: `python3 <S>/agent_brief.py --agent <name> --job audit --run <W> --input "your lens of the
plan"=<W>/lens-plan.json --input "the design"=<arch>/DESIGN.md --input "the quality bar"=<arch>/CONSTRAINTS.md [--input
"the screens"=<ux>] [--input "the product"=<product>] --say "<the mode, the address>" --text
<C>/reference/audit-request.md`, the screens for accessibility and the product for security. Start each with the
`prompt` line and no other word, at the `effort` it prints. Never give any of them the eval folder, `<evidence>/`, the
rest of `<I>/context/`, `<checkpoint>/`, another auditor's answer, the builder's or reviewers' notes, or a claim that
the work is done (S7). Each asks the context for what its role must know and hands its findings in, itself.

Then `python3 <C>/scripts/lens_run.py reports --issue-dir <I>` writes each auditor's answer to `<W>/audit-<lens>.json`.
Say each line of its `plain`: an auditor that stopped leaves its lens incomplete. A number no tool measured stays "not
measured" (S11).

## Step 5: The verdict (S8, S9)

```
python3 <C>/scripts/verdict.py collect --plan <W>/lens-plan.json --functional <W>/eval-result.json --own-tests <W>/own-tests.json --audit <lens>=<W>/audit-<lens>.json ... --issue <n> --out <W>/verdict.json --comment <W>/comment.md
```

Each lens gets pass, fail, incomplete or skipped with its reason, and so does the whole (S9). The comment says what was
checked and what was not (S16), names each failing scenario by its criterion id and the step that failed, and points to
`/fix-work` (S8). Rewrite nothing the script wrote.

## Step 6: Stop for the person, then post (S10, S15)

- **`stop` is `on`:** `python3 <C>/scripts/lens_run.py page --issue-dir <I> --issue <n>` writes the page, in the shape
  of `_shared/asking-a-person.md`, to `<W>/stop-draft.md`, and `python3 <S>/stop_page.py --command validate-work
  --issue-dir <I> --draft <W>/stop-draft.md` checks it. Show `<W>/stop.md` exactly as it is and wait. Post only on a
  plain yes: "sounds good" or "whatever you think" is not one (S10). Record it: `python3 <S>/run_check.py stop --command
  validate-work --issue-dir <I> --answer "<their words, as typed>"`, then
  `python3 <C>/scripts/verdict.py post --comment <W>/comment.md --issue <n> --issue-dir <I> --branch "$(git branch --show-current)" --stop on --reply "<their words>" > <W>/posted.json`
- **`off`:** run the same line with `--stop off` and no reply (S10).

The script posts one comment on the branch's open pull request, else on the issue (S9), and keeps the whole verdict in
the issue's status file. When it reports nothing to post on, say so and give the verdict in the reply.

## Step 7: Close the run (S12, S13, S14)

1. Compare HEAD and the porcelain status with Step 1. Any change outside `<I>` is a failure of this run: name each file
   and stop; never undo it by hand (S13).
2. What `evidence` says decides what is written:
   - `off`: nothing. The verdict is in the comment.
   - `summary`: `python3 <S>/run_check.py check --command validate-work --issue-dir <I> --summary "<at most 100 words,
     with 'Overall verdict: <verdict>.', why, and 'Not checked: <not_checked>.'>"` writes the run record and checks the
     run. Not `ok`: do the step it names and run it again, else the run is **incomplete** and the reply says so.
   - `full`: the status after each step, and by `_shared/keeping-records.md` the record that `python3
     <C>/scripts/verdict.py record --verdict <W>/verdict.json --issue-dir <I> --time <YYYYMMDD-HHMM> --read "<what the
     run read>" --posted <W>/posted.json` writes.
3. `python3 <C>/scripts/lens_run.py keep --issue-dir <I> --issue <n>` commits `<evidence>/` alone on the issue's branch;
   on the default branch it commits nothing, and you say so.

Reply in plain words: what was checked and whether it passed, what was not checked and why (first, when the hidden tests
are off), which lens failed and why, what it waits on, and the next step (`/fix-work #<n>` for each failure, else
`/learn-work`). Paths and ids go after.

## A false alarm (S19)

The person says a finding of the verdict is not a problem. This is their decision: never make it for them, and with no
reason ask for one. Name the auditor of the finding's lens (`performance-auditor`, `accessibility-auditor`,
`security-auditor`), then: `python3 <S>/false_alarms.py add --issue-dir <I> --command validate-work --raised-by <auditor>
--finding "<the finding, as the comment says it>" [--where <its place>] --reason "<their words, as typed>"`. Not `ok`: tell
the person its `plain` line; nothing was recorded. Reply that it is kept as a false alarm, that the verdict posted stays as
it is, and that `/learn-work` turns it into a lesson for the project's context, so the next audit does not raise it again.

## Boundaries

- Never change code, tests, the eval, `<product>`, `<ux>` or `<arch>`.
- Never run an eval step another way, guess a name's value, or invent a number or a tool.
- Never give an auditor or the test engineer the eval, another auditor's answer or the builder's reasoning.
- Never post while the stop is on without the person's plain yes.
- Never do an agent's work when it fails: start it again, or say what failed.

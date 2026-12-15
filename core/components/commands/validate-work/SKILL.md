---
name: validate-work
description: QA the built work of an issue, on its branch or after it merged, through lenses - functional (the hidden eval that shape-work wrote, run by a script with no agent and no score; it passes only when every scenario passes, a step outside the step library fails, an untestable scenario is listed and never counted as a pass), performance (web pages, API responses, start-up and setup, batch jobs, each measured with the tools CONSTRAINTS.md names against its numbers), accessibility (WCAG 2.2 AA, skipped when the product has no screen) and security. --lens picks lenses; by default it runs functional plus every lens CONSTRAINTS.md enforces. A lens with no number or no tool is skipped with its reason, never invented. The auditors work at once in fresh contexts and never see each other's findings or the eval. Gives one verdict per lens and overall, posts it as one comment on the pull request or the issue, and points each failure to /fix-work. Step 9 of doneness, QA tested. Changes no code. Use when someone types /validate-work, asks to "QA this", "test the build" or "check performance, accessibility or security".
user-invocable: true
argument-hint: "[--depth light|standard|deep] [#issue] [--lens functional,performance,accessibility,security] [--address <running address>]"
---
# /validate-work

The builder never saw the hidden eval; this command runs it, and has auditors who never saw the build check speed,
accessibility and security against the numbers the project set. What the command must do and never do is in
`reference/ice.md`. `<C>` is this command's folder (`.claude/skills/validate-work/`), `<S>` is
`.claude/skills/_shared/`, `<I>` the issue's folder (`.garura/project/issues/<n>/`) and `<W>` its working folder,
`<I>/context/validate-work/`. `<product>`, `<arch>`, `<evidence>` and the other places are the paths `start` prints in `places`.

## Step 1: Start (S12, S13)

1. **Issue.** The `#n` typed, else the number in the branch name (`feature/<n>-...`), else `_unfiled`. On the default
   branch (merged work) the person must type `#n`; ask for it when they did not.
2. **Start**, in one call (S14): `python3 <S>/run_check.py start --command validate-work [--issue <n>] [--depth <the
   level typed>]`. It prints the issue's folder as `issue_dir`, copies the practice pages to `<W>/pages/`, and prints
   `stop`, `models` (the auditors run on `reviewer`) and the settings, and in `depth` what they come to: work by these
   and never decide one yourself. Not `ok`: tell the person its `plain` line and stop.
3. **Nothing changes (S13).** Run `git rev-parse HEAD` and `git status --porcelain -- . ':!.garura/project/issues'` and
   keep both answers for step 7. This command never edits code, tests, the eval, `<product>`, `<ux>` or
   `<arch>` (the quality bar `<arch>/CONSTRAINTS.md` is in it).

## Step 2: Plan the lenses (S4, S5, S6, S11)

```
python3 <C>/scripts/lens_plan.py --issue-dir <I> [--lens <the lenses typed>] [--address <address>] --depth-file <W>/depth.json --out <W>/lens-plan.json
```

With no `--lens`, the plan holds functional plus every lens with a row in `<arch>/CONSTRAINTS.md`'s Enforced table (S4).
Performance runs only on rows with a number and a tool; any other row is listed as not usable, and a lens with nothing
usable is skipped with its reason (S5, S11). Accessibility is skipped when `<ux>/NO-SURFACE.md` exists (S6), and
functional when `checks.hidden-tests` is `off`, as it is at light (S16). Then the plan always holds `own-tests`, beside
any other lens: the project's own test suite, once (S18). Exit 2 (an unknown lens): say which lenses exist and stop. Never
add a number or a tool the file does not hold.

**The gatherer (S17).** Start the `context-gatherer` agent with the `gather` line that script prints and no other word, at `gather_effort`,
and wait for it: it adds the pages this work needs. Give `<W>/pages/` to each skill as `pages`, and read no other
context.

## Step 3: The functional lens, by script (S1, S2, S3, S13)

Only this lens reads the eval. No agent runs it and nothing in it is scored.

1. **The step library.** Use the copy kept beside the eval, `<evidence>/eval/steps-<kind>.yaml`. When there is none, use the
   gathered one, `<W>/pages/standards/schemas/eval/steps-command-line.yaml`.
2. **The names.** `python3 <C>/scripts/run_eval.py names --eval <evidence>/eval` lists each `[name]` with what it stands for.
   Write `<W>/names.yaml`: each name to the exact value the build gives it (a command, a path, a text), read from
   `<arch>/DESIGN.md`, the README or the code's entry points; a setup name (`[x] is set up`) to the shell command that
   sets it up. A name the sources do not settle stays out, and its steps fail (S2). Never pick a value so a step passes.
3. **Run.**
   `python3 <C>/scripts/run_eval.py run --eval <evidence>/eval --steps <each library> --project . --names <W>/names.yaml --depth-file <W>/depth.json --out <W>/eval-result.json`
   With `checks.hidden-tests` on `must-never` only those scenarios run, and the verdict says so (S16). Each
   scenario runs on a fresh copy of the project (S13). A step outside the library fails its scenario and is never done
   another way (S2). `@untestable` scenarios and Untestable lines are listed with their reasons and never counted as a
   pass (S3). The lens passes only when every scenario passes (S1).

**The project's own tests (S18).** When the plan runs `own-tests`: `python3 <C>/scripts/own_tests.py --plan
<W>/lens-plan.json --out <W>/own-tests.json`. A failing suite fails the whole verdict. Say "the project's own tests, n
passed" everywhere, never that a hidden check passed.

## Step 4: The auditors, at once (S7, S11)

Start one agent for each other lens the plan runs, in one message (`<W>/pages/standards/rules/concurrent-fanout.md`:
each reads only the code and what its lens's `gives` names, writes nothing in the tree, none reads another's answer;
wait for all before Step 5). Each runs on `models.reviewer`:

| Lens | Agent | Pass it |
|---|---|---|
| performance | `performance-auditor` | the plan's `budgets` (kind of work, number, reason, command) and `not_usable` rows, the address when given |
| accessibility | `accessibility-auditor` | the mode (deep or quick), the tool rows, the address, `<ux>` (the source of each flow holds its states and its floor; the HTML shows them) |
| security | `security-auditor` | the mode (code or running product), the tool rows, the address, `<product>` for the Must never lines |

Give each one also `<arch>/DESIGN.md`, `<arch>/CONSTRAINTS.md` and the code, all through its brief:

`python3 <S>/agent_brief.py --agent <name> --job audit --run <W> --input "your lens of the plan"=<W>/lens-plan.json --input "the design"=<arch>/DESIGN.md --input "the quality bar"=<arch>/CONSTRAINTS.md [--input ...] --say "<the mode, the address>" --text <C>/reference/audit-request.md`

Start it with the `prompt` line and no other word, at the `effort` it prints (the Agent tool's `effort`). Never give any
of them anything on its `never` list: the eval folder, `<evidence>/`, the rest of `<I>/context/`, `<checkpoint>/`, another
auditor's answer, the builder's or reviewers' notes, or a claim that the work is done (S7). Save each answer as it is to
`<W>/audit-<lens>.json`. A number the agent did not measure stays "not measured" (S11).

## Step 5: The verdict (S8, S9)

```
python3 <C>/scripts/verdict.py collect --plan <W>/lens-plan.json --functional <W>/eval-result.json --own-tests <W>/own-tests.json --audit <lens>=<W>/audit-<lens>.json ... --issue <n> --out <W>/verdict.json --comment <W>/comment.md
```

Each lens gets pass, fail, incomplete or skipped with its reason, and so does the whole (S9). Under them the comment says
in plain words what was checked and what was not, and a pass with something left out reads "pass, for what was checked"
(S16). Never say that more passed than it names. The comment names each
failing scenario by its criterion id (`<feature-id>/criterion-<n>` or `/never-<n>`), the page line it covers, and the
step that failed in plain words, never the eval's exact check, and points to `/fix-work` (S8). A step outside the
library is shown as the eval's fault, for a person, not as a defect. Read the comment once as the person will; rewrite
nothing the script wrote.

## Step 6: Stop for the person, then post (S10, S9)

- **`stop` is `on`:** write the page by `_shared/asking-a-person.md` ("The page at a stop")
  to `<W>/stop-draft.md`: what was checked, what was not (`not_checked`) and what the verdict means for the work, the verdict of each lens, what is left open, and a link to the comment. Show it exactly as it is and wait (S15). Before they see it, run
  `python3 <S>/stop_page.py --command validate-work --issue-dir <I> --draft <W>/stop-draft.md` and show `<W>/stop.md`. Post only on a plain yes: "sounds good" or "whatever you think" is not one (S10).
  `python3 <C>/scripts/verdict.py post --comment <W>/comment.md --issue <n> --issue-dir <I> --branch "$(git branch --show-current)" --stop on --reply "<their words>" > <W>/posted.json`
- **`off`:** run the same line with `--stop off` and no reply (S10).

Before the post, record the yes: `python3 <S>/run_check.py stop --command validate-work
--issue-dir <I> --answer "<their words, as typed>"`.

The script posts one comment on the branch's open pull request, else on the issue, through the platform adapter's verbs
(S9). It also keeps the whole verdict in the issue's status file. When it reports nothing to post on, say so and give
the verdict in the reply.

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
3. On the issue's branch, commit what changed in `<evidence>/` alone through the `commit-files` skill (`docs(runs):
   validate-work run for #<n>`). On the default branch, leave it uncommitted and say so. Never commit the status file or
   `<W>`.

Reply in plain words: what was checked and whether it passed, what was not checked and why (first, when the hidden tests
are off), which lens failed and why, what it waits on, and the next step (`/fix-work #<n>` for each failure, else
`/learn-work`). Paths and ids go after.

## Boundaries

- Never change code, tests, the eval, `<product>`, `<ux>` or `<arch>` (with `<arch>/CONSTRAINTS.md`).
- Never run an eval step another way, guess a name's value, or invent a number or a tool.
- Never give an auditor the eval, another auditor's answer or the builder's reasoning.
- Never post while the stop is on without the person's plain yes.

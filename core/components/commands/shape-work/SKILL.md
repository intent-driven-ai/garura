---
name: shape-work
description: Turn the product model and the technical design into one issue, one branch and a plan of small, ordered tasks - find the work's issue or create it with a short body, cut feature/<n>-<slug> from the default branch, write the plan and the task list (vertical slices, riskiest first, about one task per feature, a checkpoint every three tasks, every live acceptance criterion and "Must never" line covered), and keep a hidden eval of each planned feature where no builder reads it. Step 4 of doneness, stories ready. Never changes the product model or the design and writes no code. Use when someone types /shape-work, says "plan the work" or "break this into tasks", or the design is ready and building comes next.
user-invocable: true
model: opus
argument-hint: "[--depth light|standard|deep] [#issue] [what the work is, in a few words]"
---
# /shape-work

The product model says what to build and the design says how. This command cuts the work into tasks a builder takes one
at a time, on one issue and one branch. The issue stays short; the detail lives on the branch: `<specs>/plan.md` holds a
block for each task and checkpoint, and `<specs>/todo.md` is the checklist only, one line each (`- [ ] Task <n>: <title>`,
`- [ ] Checkpoint: <name>`), which every later command ticks; all read it through `_shared/tasks.py`. The rest is in `reference/ice.md`.

`<C>` is this command's folder (`.claude/skills/shape-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's
folder (`.garura/project/issues/<n>/`) and `<W>` is `<I>/context/shape-work/`. `<product>`, `<ux>`, `<arch>`, `<specs>`,
`<evidence>`, `<checkpoint>` and the other places are the paths `start` prints in `places` (before it, `python3 <S>/places.py`).

## Step 1: Start (S11, S12)

1. Stop if `<product>` does not exist: say plainly that `/specify-product` comes first. Stop if `<arch>/DESIGN.md` does
   not exist: say that `/design-tech` comes first.
2. Fingerprint what this command only reads, to prove it changed nothing (S11): `python3 <C>/scripts/check_task_plan.py
   snapshot --out <checkpoint of _unfiled>/shape-work-snapshot.json` (`python3 <S>/places.py --issue _unfiled`)

## Step 2: The issue (S1)

1. The title and summary: the words typed after the command, else drafted from `<product>/README.md`: the product's name
   and the live intents this work serves. The summary is one paragraph on what it delivers, in the product's words.
2. Run `python3 <C>/scripts/resolve_issue.py resolve [--issue <n>] --branch "$(git branch --show-current)" --title
   "<title>" --summary "<summary>"`. It reads a typed or branch issue, else uses the open issue whose title matches,
   else creates exactly one issue with a short body: the summary and a pointer to `<specs>/plan.md` (S1).
3. `ambiguous`: ask which issue it is, by `_shared/asking-a-person.md`, showing each candidate's number and title.
   `missing` or `closed`: say why and stop. `read`, `found` or `created`: the issue is `#n`; move the snapshot into
   `<checkpoint>`, then start the run, in one call (S12, S17):
   `python3 <S>/run_check.py start --command shape-work --issue-dir <I> [--depth <the level typed>]`
   It copies the practice pages to `<W>/pages/` and prints the settings, and in `depth` what they come to: work by these
   and never decide one yourself (S18). Not `ok`: tell the person its `plain` line and stop. Say the `depth` line, and
   `writer` when it prints one. `waiting`: show that page again.

## Step 3: The branch (S2)

When `resolve` says `on_branch: true`, stay. Else, when a branch `feature/<n>-*` exists here or on the remote, switch to
it. Else switch to the default branch (`default_branch`), pull it (with `remote: false`, skip the pull and say so in one
line, S14), and use `cut-branch` with `pages`, the branch name `resolve` returned and `push_to_origin: false` (S2).

**The gatherer (S21).** Start the `context-gatherer` agent with the `gather` line of the start and no other word, at `gather_effort`, and
wait for it: it adds the pages this work needs. Give `<W>/pages/` to each skill as `pages`, and read no other context.

On the branch, run `python3 <C>/scripts/resolve_issue.py commit-docs --issue <n> > <W>/docs.json`: it commits what the
earlier commands left uncommitted in `<product>`, `<ux>`, `<arch>` and `<notes>` as one commit, "docs: the
product model and the design for #<n>" (S16). On `stop`, show the other uncommitted files it names, ask the person to
commit or set them aside, and stop.

## Step 4: Never overwrite an open plan (S3)

Run `python3 <C>/scripts/check_task_plan.py guard --issue <n> > <W>/guard.json`.

- `none` or `done`: write a new plan. Git keeps the old one. `same-issue`: re-plan in place; ticked tasks stay ticked.
- `other-work-open`: stop and ask, by `_shared/asking-a-person.md`. Show which issue the open plan belongs to and how
  many of its tasks and checkpoints are open; offer three ways on: finish it first, drop it on purpose, or put this plan
  elsewhere. Never delete, overwrite or rename its files yourself (S3).

## Step 5: Plan, in plan mode (S4, S5, S6, S7)

Read, and write no code: this step writes only under `<specs>` and `<W>`.

1. List what the plan must cover:
   `python3 <C>/scripts/check_task_plan.py criteria > <W>/criteria.json`
2. Use the `author-task-plan` skill. Hand it the issue number, `pages`, the paths of `<product>`, `<arch>/DESIGN.md` (with
   the sources under `<ux>` when there are any), `<arch>/CONSTRAINTS.md`, `<specs>` and the repository, `<W>/criteria.json`, the guard's answer, and the
   answers in `<I>/context/grounding-questions.md`. It writes `<specs>/plan.md` (starting with `Source spec: <product>/` and
   `Issue: #<n>`, S7, then the task and checkpoint blocks) and `<specs>/todo.md` (the matching checklist), and returns its
   open questions and the assumptions that matter most.
3. Check, and hand every error back to the skill until the check passes (S4, S5, S6, S7, S11, S13):
   `python3 <C>/scripts/check_task_plan.py check --issue <n> --snapshot <checkpoint>/shape-work-snapshot.json > <W>/check.json`
   Each warning is fixed or named under Risks in `<specs>/plan.md`. Never edit the script to pass.
   `[task-size]`: a task block is about 110 words; point to the pages instead of repeating them (S19).
   `[task-count]` or `[xs-join]`: join the tasks, about one task per feature (S13). `[test-only]`:
   drop the task and put its check in the checkpoint after the tasks it tests (S15).

## Step 6: The hidden eval (S8)

With `checks.hidden-tests` on `off`, as at light, write none, read no page about them and go to Step 7; the reply says
that there are no hidden tests, also for what is risky (S8).

Else use the `author-hidden-eval` skill: give it `pages`, `<W>/criteria.json` for the planned features alone, the
feature pages with their capability pages (the refusal messages), `<arch>/DESIGN.md`, the sources under `<ux>`,
`<W>/depth.json` and the folder `<evidence>/eval/`. It writes `<evidence>/eval/<feature-id>.feature` for each (on `must-never`, a
scenario for each "Must never" line only, S18) with its step library. Then check again, adding `--eval <evidence>/eval --steps
<evidence>/eval/steps-<kind>.yaml --depth-file <W>/depth.json`, and hand every error back until it passes. The eval folder is
never named in `<specs>` and never given to the reviewer or a builder (S8).

## Step 7: Fresh eyes (S9, S18)

`checks.fresh-review` says how many rounds: none at `off` (go to Step 8), one at `risky` (of the risky features and what
they touch; the script below sees to it) and `once`, two at `twice`. Write the brief of the `fresh-eyes-reviewer` agent:
only the work (`<specs>`), the contract (`<product>`, `<arch>/DESIGN.md`, `<arch>/CONSTRAINTS.md`) and the questions, word for word. Never
pass it `<evidence>/eval/`, `<W>`, the skills' answers, this run's notes or any claim that the plan is done (S9).

`python3 <S>/agent_brief.py --agent fresh-eyes-reviewer --job review --run <W> --input "the work"=<specs> --input "the product model"=<product> --input "the design"=<arch>/DESIGN.md --input "the quality bar"=<arch>/CONSTRAINTS.md --text <C>/reference/review-questions.md`

Start the agent with the `prompt` line it prints and no other word, at the `effort` it prints (the Agent tool's
`effort`). Save its answer to `<W>/review.md`.

Hand each problem to `author-task-plan` in fix mode and rerun the Step 5 and 6 checks once. A second round is a new
brief, answered in `<W>/review-2.md`. What is left goes to Step 8 as an open point.

## Step 8: One page, then ask once (S10, S20)

Gather every open question from Steps 5 to 7: the plan's questions, each Untestable reason only a person can clear, and
what the review left. Drop each question that `<product>`, `<arch>`, the repository or the context already answers.
Write each one to `<I>/context/grounding-questions.md` before you show it.

- **`stop` is `on`:** write the page by `_shared/asking-a-person.md` ("The page at a stop") to `<W>/stop-draft.md`: what
  the work delivers, the issue and the branch, the tasks grouped by checkpoint, the riskiest one and why it comes first,
  what the eval cannot test, then every question at once, each with its proposed answer and what it rests on (S10). Show
  it exactly as it is and wait for their reply (S20). Before they see it, run `python3 <S>/stop_page.py --command
  shape-work --issue-dir <I> --draft <W>/stop-draft.md` and show `<W>/stop.md`. "Whatever you think" or "sounds good" is
  not a yes: ask again as the shared rule says. Fold each correction in through the skill, rerun the checks and show a
  new page.
- **`off`:** the stop is skipped, with no page: write each proposed answer under Open questions in `<specs>/plan.md` as an
  assumption, and go on.

On an explicit yes, record it in their own words: `python3 <S>/run_check.py stop --command shape-work --issue-dir <I>
--answer "<their words, as typed>"`. It keeps the yes in `<evidence>/approvals.md`; not
`ok`: correct the page and show it again.

## Step 9: Land the plan (S10, S12, S17)

On an explicit yes, or with the stop off:

1. Mark the issue with a link to the plan (S10):
   `python3 <C>/scripts/resolve_issue.py mark-plan --issue <n> --branch <branch> > <W>/mark.json`
2. Close the run as `evidence` says (S12, S17). `off`: write nothing. `summary`: `python3 <S>/run_check.py check
   --command shape-work --issue-dir <I> --summary "<at most 100 words: the tasks, what was decided, what is left open>"`
   writes the run record and checks the run. Not `ok`: do the step it names and run it again, else the run is
   **incomplete** and the reply says so. `full`: the status after each step and the run record, by
   `_shared/keeping-records.md`: what it read, the issue and how it was found, the branch, the tasks and checkpoints,
   each decision with what it rests on, the check's last result, the review's findings and what was done with each, the
   questions, and what is left open. No record names an eval file.
3. Commit `<specs>`, `<evidence>/eval/` when there is one, and `<evidence>` on the branch, in one commit whose message names the
   issue (`chore(plan): tasks for #<n>`). Nothing else rides along (S10).

Reply in plain words: what the work is, how many tasks and checkpoints it holds, which task is riskiest and why it comes
first, what waits on them, and that `/build-work` comes next. With a remote, the plan's link works once it is pushed.

## Boundaries
- Never change `<product>`, `<ux>` or `<arch>`; never write code here.
- Never put the eval, or a pointer to it, in `<specs>`; never give it to a reviewer or builder.

---
name: shape-work
description: Turn the product model and the technical design into one issue, one branch and a plan of small, ordered tasks - find the work's issue or create it with a short body, cut feature/<n>-<slug> from the default branch, write the plan and the task list (vertical slices, riskiest first, about one task per feature, a checkpoint every three tasks, every live acceptance criterion and "Must never" line covered), and keep a hidden eval of each planned feature where no builder reads it. Step 4 of doneness, stories ready. Never changes the product model or the design and writes no code. Use when someone types /shape-work, says "plan the work" or "break this into tasks", or the design is ready and building comes next.
user-invocable: true
model: sonnet
argument-hint: "[<product>] [--depth light|standard|deep] [#issue] [what the work is, in a few words]"
---
# /shape-work

This command holds the workflow: who does each step, where it stops for the person, and which script checks the result. The
plan is the delivery lead's work, the hidden eval the eval engineer's, and the issue, the branch and the commits are scripts'.
Read no page of the product, the design, the plan or the eval yourself, write none, and judge none: what you need to know
stands in what the scripts print. Only you speak to the person.

It leaves `<specs>/plan.md`, a block for each task and checkpoint, and `<specs>/todo.md`, the checklist every later command
ticks (`- [ ] Task <n>: <title>`, `- [ ] Checkpoint: <name>`), on one issue and one branch, and the hidden eval in `<eval>`.

`<S>` below is `.claude/skills/_shared/`, `<C>` is `.claude/skills/shape-work/`, `<I>` the issue's folder, `<W>` its working
folder, `<I>/context/shape-work/`, and `<product>`, `<arch>`, `<specs>`, `<eval>` and the other places are the paths `start`
prints in `places`.

**The loop.** A script that ends a step prints `next`. Do what it says, every time, until it says `go-on`:
- `start`: start the agent it names with the `prompt` line it prints and no other word, on the `model` and at the `effort` it
  prints (the Agent tool's `model` and `effort`; S22). Always start a new one: a finished agent is never woken, and the files
  hold all it needs. Never start a fork. When the agent ends, run the script the step names for what comes next.
- `stop`: tell the person `plain`, and stop.

## Step 1: The issue, and the start (S1, S11, S12, S18, S23)

0. **The product.** `python3 <S>/places.py` prints the repository's `products`. When the first word typed is one of them, it
   is the product the work is on (`/shape-work argus ...`), and the words after it say what the work is (S23).
1. `python3 <C>/scripts/resolve_issue.py resolve [--issue <n>] [--product <the product>] --branch "$(git branch --show-current)"
   [--title "<the words typed after the command and the product>"]`. With no title, the script drafts the title and the summary from the product's own words. It
   reads a typed or branch issue, else uses the open issue whose title matches, else creates exactly one issue with a short
   body that points to the plan (S1).
2. `ambiguous`: ask which issue it is, by `_shared/asking-a-person.md`, showing each candidate's number and title.
   `missing` or `closed`: say why and stop. `waits`, here or in Step 8: follow `_shared/sending-to-the-tracker.md`.
   `read`, `found` or `created`: the issue is `<n>`, a number (#12) or the tracker's key (PAY-123).
3. `python3 <S>/run_check.py start --command shape-work --issue <n> [--product <the product>] [--depth <the level typed>]`. It
   takes the product named, else the issue's, else the only one, keeps it for the issue and prints it as `product`; with
   several and none known it is not `ok` and names them (S23). It fingerprints the product model, the screens and the design, so the run can prove it changed nothing (S11), prints the settings and in `depth` what
   they come to: say that line, work by the settings and never decide one yourself (S18). It also prints the line that starts
   the delivery lead: keep it for Step 4. Not `ok`: tell the person its `plain` line and stop (S12). When it prints `repositories`,
   read `<S>/code-apart.md` first and say its `where` line: the code is in repositories of its own, and each task names one (S24).

## Step 2: The branch, and what the earlier commands left (S2, S14, S16)

1. `python3 <C>/scripts/resolve_issue.py switch --branch <the branch resolve named> [--on-branch, when resolve said
   on_branch] --default-branch <default_branch> [--no-pull, when resolve said remote: false]`. It stays, switches to the
   branch, or cuts it from the default branch after a pull (S2). Without a remote, say in one line that the pull was skipped
   (S14). Not `ok`: tell the person its `reason` and stop.
2. `python3 <C>/scripts/resolve_issue.py commit-docs --issue <n> --out <W>/docs.json` commits what specify-product, design-ux
   and design-tech left uncommitted as one commit (S16). On `stop`, show the files it names, ask the person to commit or set
   them aside, and stop.

## Step 3: Never overwrite an open plan (S3)

`python3 <C>/scripts/check_task_plan.py guard --issue <n> > <W>/guard.json`

- `none`, `done` or `same-issue`: go on. The delivery lead plans in place on `same-issue`, and ticked tasks stay ticked.
- `other-work-open`: stop and ask, by `_shared/asking-a-person.md`. Show which issue the open plan belongs to and how many of
  its tasks and checkpoints are open; offer three ways on: finish it first, drop it on purpose, or put this plan elsewhere.
  Never delete, overwrite or rename its files yourself (S3).

## Step 4: The delivery lead plans (S4, S5, S6, S7, S13, S15, S19, S21)

Follow the loop from the line start printed; after the agent, `python3 <S>/handoff.py next --command shape-work --issue-dir <I>`.
The delivery lead asks the context for what its role must know, plans, runs the plan's check and hands its work in. What the
plan must hold is its job: every live criterion and "Must never" line covered (S4), small tasks with a check (S5, S13, S15,
S19), riskiest first with checkpoints and the set-up task (S6), and the plan's first lines (S7).

`handoff.py next` runs the plan's check, `check_task_plan.py check`, each time the work is handed in. It names every problem at
once, all of them go to one new delivery lead through the loop, up to three rounds in a run; when the check still fails after
the third, it says `stop` with what fails (S22). So at `go-on` the check passed: never run it again yourself.

## Step 5: Fresh eyes (S9, S18)

`checks.fresh-review` says how many rounds: none at `off` (go to Step 6), one at `risky` (of the risky features and what they
touch; the script sees to it) and `once`, two at `twice`. For each round write the brief, word for word:
`python3 <S>/agent_brief.py --agent fresh-eyes-reviewer --job review --run <W> --input "the work"=<specs> --input "the product model"=<product> --input "the design"=<arch>/DESIGN.md --input "the quality bar"=<arch>/CONSTRAINTS.md --text <C>/reference/review-questions.md`
Start the agent with the `prompt` line it prints and no other word, on `models.reviewer` and at the `effort` it prints, a new
one each round. Never pass it the eval, what the delivery lead handed in or any claim that the plan is done (S9). When it ends,
`python3 <S>/handoff.py next --command shape-work --issue-dir <I> --role fresh-eyes-reviewer`, and the loop: with findings a
new delivery lead puts them right, and the check runs again.

## Step 6: The hidden eval (S8, S18, S22)

`python3 <C>/scripts/hidden_eval.py start --issue-dir <I>`. With `checks.hidden-tests` off, as at light, it says `go-on` and
no eval is written, also for what is risky: the reply says there are no hidden tests (S8). Else it starts the eval engineer
through the loop; after the agent, `python3 <C>/scripts/hidden_eval.py next --issue-dir <I>`. It runs the eval's check, and all
of its errors go to one new eval engineer, once in a run, then to the person (S22). The eval engineer gets the feature pages
and the design and never the plan; nobody else gets the eval or its folder, and you never open it (S8, S9).

## Step 7: One page, then ask once (S10, S20)

`python3 <S>/handoff.py page --command shape-work --issue-dir <I>`, by the setting `human.shape-work`:

- **`on`:** it makes the one page of at most 600 words, `<W>/stop.md`, checked as `python3 <S>/stop_page.py --command
  shape-work` checks it, and says `ask`. The page holds what the plan delivers, the riskiest task and why it comes first, the
  assumptions that matter most, every open question with its proposed answer, the eval engineer's among them, and links to
  the plan and the task list (S20). Your reply is `show`, exactly as it is. Then wait.
- **`off`:** nobody is asked, and the proposed answers stand (S10).

"Whatever you think" or "sounds good" is not a yes: ask again as `_shared/asking-a-person.md` says. On an explicit yes:
`python3 <S>/run_check.py stop --command shape-work --issue-dir <I> --answer "<their words, as typed>"`. It keeps the yes in
`<evidence>/approvals.md`. Not `ok`: do what `plain` says. When they want something changed instead:
`python3 <S>/handoff.py fix --command shape-work --issue-dir <I> --say "<their words, as typed>"`, the loop, Step 6 again (an
eval only gains scenarios), and this step again.

## Step 8: Land the plan (S10, S12, S17)

1. `python3 <C>/scripts/resolve_issue.py mark-plan --issue <n> --out <W>/mark.json` marks the issue with a link to the plan (S10),
   and records the `repositories` the plan needs, where the code is in its own (S24).
2. Close the run as `evidence` says (S12, S17). `off`: write nothing. `summary`: `python3 <S>/run_check.py check --command
   shape-work --issue-dir <I> --summary "<at most 100 words: the tasks, what was decided, what is left open>"` writes the run
   record and checks the run. Not `ok`: do the step it names and run it again, else the run is **incomplete** and the reply
   says so. `full`: the status after each step and the run record, by `_shared/keeping-records.md`: the issue and how it was
   found, the branch, what each agent handed in (its `says`, decisions and notes), each finding and what was done with it,
   the questions and their answers. No record names an eval file.
3. `git add <specs> <eval> <evidence>` (the eval only when there is one) and `git commit -m "chore(plan): tasks for <named>"`, or `"chore(plan): the tasks"` when `start` printed no `named`,
   on the branch. Nothing else rides along (S10). With `repositories`: `python3 <S>/where.py commit --issue-dir <I> --message "<that subject>"`.

Reply in plain words: what the work is, how many tasks and checkpoints it holds, which task comes first and why, what waits on
the person, whether there are hidden tests, and that `/build-work` comes next, with several `repositories` once in each, in a session of its own (S24). File paths go after.

## Boundaries

- Never change `<product>`, `<ux>` or `<arch>`; never write code here.
- Never do an agent's work when it fails: start it again, or say what failed.
- Never put the eval, or a pointer to it, in `<specs>`; never give it to the delivery lead, a reviewer or a builder.

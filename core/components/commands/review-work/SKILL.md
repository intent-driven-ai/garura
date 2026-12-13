---
name: review-work
description: Put an issue's finished, committed work up for review and give it a verdict - check the tree is clean, every task in tasks/todo.md is ticked (or the person named the part to review) and the branch is ahead of its base; push the branch and open its one pull request (or update it) with a body built from tasks/plan.md that closes the issue; then start three reviewers at once in fresh contexts - a code reviewer on five axes, a security auditor and a coverage reviewer for the promised criteria - plus the floor guard and the mechanical scan; merge their findings, decide by rule (any Critical or Required, a floor-guard hit or an uncovered criterion means changes requested) and post one plain-words comment, worst first. Never merges. GitHub or GitLab. Step 6 of doneness, reviewed. Use when someone types /review-work, says "review it" or "raise the PR", or build-work has finished the tasks.
user-invocable: true
argument-hint: "[--depth light|standard|deep] [#issue] [only <task ids>]"
---
Adapted from addyosmani/agent-skills@57d90c8 .claude/commands/review.md, .claude/commands/ship.md, skills/code-review-and-quality/SKILL.md (MIT)

# /review-work

The work is built and committed. This command puts it up as one pull request and asks reviewers who did not write it
whether it may merge. What it must do and never do is in `reference/ice.md`. `<C>` is this command's folder
(`.claude/skills/review-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's folder
(`.garura/project/issues/<issue>/`), `<W>` the run's folder `<I>/context/review-work/`. Nothing here, and nothing handed
to a reviewer, ever comes from `<I>/eval/`.

## Step 0: Start

1. **Issue.** The `#n` typed, else the number in the branch name (`feature/<n>-...`). With neither, stop: a pull request
   must close an issue, so `/shape-work` comes first.
2. **Part.** `only 1,2` after the command, or the person saying which tasks to review, gives the part (`--only`).
   Otherwise the whole list is reviewed.
3. **Settings** from `.garura/core/config.yaml`: `human.review-work` (`off` when absent), `models.reviewer`,
   `models.builder`, `platform`.
4. **Models (S8).** `python3 <C>/scripts/merge_findings.py models --reviewer <models.reviewer> --builder
   <models.builder> --second <models.second-reviewer>`. Exit 1: stop and ask the person to set the model it names to
   another one.
5. **Status.** Read `<I>/status/review-work.json`. When it names a step, say where the last run stopped and resume
   there. Rewrite it after every step (`step`, `head`, `pr`, `verdict`), and keep its `posted` list as the post step
   wrote it. Then `python3 <S>/run_check.py start --command review-work --issue-dir <I> [--depth <the level typed>]`
   (S11). It writes `<W>/depth.json`; `highest` there is the depth of this review, raised when one task is risky (S12).

Every stop for the person below asks by `_shared/asking-a-person.md`: what they decide, then each question with a
proposed answer and what it rests on.

## Step 1: Check before anything leaves the machine (S1)

`python3 <C>/scripts/precheck.py --todo tasks/todo.md [--only <ids>] > <W>/precheck.json`

Both scripts of this step and the next read the task files through the shared reader (`_shared/tasks.py`): the ticks
from `tasks/todo.md`, the criteria each task covers from its block's `**Covers:**` line in `tasks/plan.md`.

Exit 1: stop, push nothing, and tell the person each `problems` line in plain words: commit or set aside the changes,
finish the open tasks with `/build-work` (or name the part to review), or add the work first. Exit 2: stop and say what
cannot be read. Keep `base`, `merge_base`, `head` and `left_out` for the steps below.

## Step 2: The self-review and the body (S2)

1. Use the `assess-pr` skill with the issue, `merge_base`, `tasks/todo.md` and `out: <W>/self-review.md`. Its checklist
   informs the people who read the pull request; it never decides the verdict and no reviewer sees it.
2. `python3 <C>/scripts/pr_body.py --plan tasks/plan.md --todo tasks/todo.md --issue <n> [--only <ids>] --self-review
   <W>/self-review.md --out <W>/pr-body.md` Exit 1 (no title, a plan of another issue): stop and say so. Keep `title`
   and `criteria`.

## Step 3: Push and open the pull request (S2, S6)

Use the `open-pr` skill with `title`, `body_file: <W>/pr-body.md`, `base` and `out: <W>/pr.json`. It pushes the branch
and opens the one pull request, or updates the open one, through the platform adapter's verbs (GitHub or GitLab, as
`platform` says). A failure: stop and show the host's message. `on_target: false`: tell the person the open pull request
points at another base, and go on. `pushed: false` with a `note`: the project has no git remote, so the push was
skipped; tell the person that line and go on (S10). With `platform: local` the pull request is a file in the project and
no code host is called. Tell the person its address now.

## Step 4: What the reviewers receive (S3)

`python3 <C>/scripts/reviewer_inputs.py --merge-base <merge_base> --criteria <criteria, comma-separated> --out-dir <W>/inputs`

It writes the diff with no commit message, the touched files, the feature pages, the design and the constraints, and
leaves out `.garura/` and `tasks/`. Name any `missing_pages` in the run record; a page that cannot be found is never
guessed.

## Step 5: Review, all at once (S3, S8)

Read-only fan-out (`concurrent-fanout.md`): every reviewer and check only reads the change, writes only its own file in
`<W>`, and none reads another's. Start all of them in one message and wait for every one before Step 6.

- **Agents, on `models.reviewer`, each in a fresh context.** Light: the `code-reviewer` alone. Standard: all three.
  Deep: all three, and a second `code-reviewer` with its own brief on `models.second-reviewer`, saved to
  `<W>/second.json` (S12). Write each one's brief, with what `<W>/inputs/inputs.json` names (the diff, the touched
  files, the feature pages, the contract, the criteria) and the commit `head`:
  `python3 <S>/agent_brief.py --agent <name> --job review --run <W> --input "the change and what it must meet"=<W>/inputs --say "The commit: <head>. Start from inputs.json."`
  Start each with the `prompt` line it prints and no other word: never the self-review, the pull request's text, a
  commit message, a run record, another reviewer's answer or anything from `<I>/eval/`.
  - `code-reviewer`: the five-axis review, tests first, with its verification story.
  - `security-auditor`: in code mode, on the diff.
  - `coverage-reviewer`: which promised criteria a test really checks, and the gaps.
  Save each answer as it came to `<W>/code.json`, `<W>/security.json`, `<W>/coverage.json`.
- **The floor guard** on the whole change, the five weakening moves:
  `python3 .claude/skills/_shared/floor_guard.py --base <merge_base> --out <W>/floor.json`, and keep its exit code (2
  means it could not run).
- **The mechanical scan:** the `check-pr-quality` skill with the issue, `diff_path: <W>/inputs/change.diff`,
  `changed_paths: <W>/inputs/touched.txt`, `out_dir: <W>/scan`.

An agent that returns no JSON gets one retry with the same inputs; then its file stays missing.

## Step 6: Merge and decide (S4, S7, S9)

```
python3 <C>/scripts/merge_findings.py merge --code <W>/code.json --security <W>/security.json \
  --coverage <W>/coverage.json --floor <W>/floor.json --floor-exit <code> --quality <W>/scan/findings.json \
  --criteria <criteria> --head <head> --reviewer-model <models.reviewer> --builder-model <models.builder> \
  --depth-file <W>/depth.json [--second <W>/second.json --second-model <models.second-reviewer>] \
  --out <W>/review.json --comment-out <W>/comment.md
```

It merges the same problem found by several reviewers into one finding with the worst label and every finder named (S9),
counts problems and not rows, sorts worst first, and decides by rule: any Critical or Required, a floor-guard hit or an
uncovered criterion is changes requested; else approve (S4). Exit 2 (a report missing or unreadable, a floor guard that
could not run): there is no verdict; post nothing, and stop and tell the person which reviewer or check failed (S7).
Never write or change a verdict by hand.

## Step 7: The person's stop

With `human.review-work: on`, write the page by `_shared/asking-a-person.md` ("The page at a stop") to
`<W>/stop-draft.md`: the verdict and why, the worst problems in plain words, what nobody checked at this depth, and a
link to the comment. Run `python3 <S>/stop_page.py --command review-work --issue-dir <I> --draft <W>/stop-draft.md`,
show `<W>/stop.md` exactly as it is and wait for an explicit yes ("post it", "yes"; S13); the person may add a note
above the comment but not change the verdict. Record it:
`python3 <S>/run_check.py stop --command review-work --issue-dir <I> --answer "<their words, as typed>"`, or `--skipped`
with it `off`. The verdict is posted either way.

## Step 8: Post it once, never merge (S5, S6)

`python3 <C>/scripts/merge_findings.py post --comment <W>/comment.md --head <head> --pr <pr.json number> --status <I>/status/review-work.json`

It posts through the adapter's `comment-pr` verb, once for each commit; a rerun on the same commit posts nothing. Never
merge, approve or close the pull request here.

## Step 9: Record the run

Write `<I>/runs/review-work-<YYYYMMDD-HHMM>.md`: the issue, the part reviewed and the tasks left out, the pull request
and whether it was opened or updated, which self-review and taxonomy rules the context tool gave (tier and path), each
reviewer's model and count of findings, the floor guard's result, the verdict and its reasons, the stop (taken or
skipped), and what is left open. Close the run: `python3 <S>/run_check.py check --command review-work --issue-dir <I>
--record <that file>` (S11). It sets the status to `done` only when every step left its output, in order, and no
reviewer opened what it may not see. Not `ok`: do the step it names and run it again; what cannot be put right leaves
the run **incomplete**, and the reply says what is missing. Never write `done` by hand. Commit it alone through the
`commit-files` skill (`docs(runs): review-work run for #<n>`), then push it with `open-pr`'s `push`. Never commit the
status file.

Reply in plain words: the verdict and why, the worst problem first, what the person does next (fix and run
`/review-work` again, or merge with `/merge-work`), then the pull request's address.

## Boundaries

- Never push or open anything before Step 1 passes. Never force-push.
- Never merge. Never hand a reviewer another reviewer's findings, the author's reasoning or the eval.

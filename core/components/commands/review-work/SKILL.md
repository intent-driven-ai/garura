---
name: review-work
description: Put an issue's finished, committed work up for review and give it a verdict - check the tree is clean, every task in tasks/todo.md is ticked (or the person named the part to review) and the branch is ahead of its base; push the branch and open its one pull request (or update it) with a body built from tasks/plan.md that closes the issue; then start three reviewers at once in fresh contexts - a code reviewer on five questions, a security auditor and a coverage reviewer for the promised criteria - plus the floor guard and the mechanical scan, whose matches are only hints; merge their findings, decide by rule (any Critical or Required, a floor-guard hit or an uncovered criterion that no person accepted means changes requested) and post one plain-words comment, worst first. A second review checks only the last findings and what changed since, or the whole change when it goes deeper. With --accept, records that a person accepts findings as they are, with the reason, and keeps them as owed. Never merges. GitHub or GitLab. Step 6 of doneness, reviewed. Use when someone types /review-work, says "review it" or "raise the PR", or build-work has finished the tasks.
user-invocable: true
argument-hint: "[--depth light|standard|deep] [#issue] [only <task ids>] | --accept <F1,F2|all> --reason \"<why>\" [--until <date>]"
---
# /review-work

The work is built and committed. This command puts it up as one pull request and asks reviewers who did not write it
whether it may merge. What it must do and never do is in `reference/ice.md`. With `--accept`, go to "Accept a finding"
at the end: nothing is reviewed. `<C>` is this command's folder (`.claude/skills/review-work/`), `<S>` is
`.claude/skills/_shared/`, `<I>` the issue's folder (`.garura/project/issues/<issue>/`), `<W>` the run's folder
`<I>/context/review-work/`. Nothing here ever comes from `<I>/eval/`.

## Step 0: Start

1. **Issue.** The `#n` typed, else the number in the branch name (`feature/<n>-...`). With neither, stop: a pull request
   must close an issue, so `/shape-work` comes first.
2. **Part.** `only 1,2`, or the person saying which tasks to review, gives the part (`--only`); else the whole list.
3. **Settings** from `.garura/core/config.yaml`: `human.review-work` (`off` when absent), `models.reviewer`,
   `models.builder`, `platform`.
4. **Models (S8).** `python3 <C>/scripts/merge_findings.py models --reviewer <models.reviewer> --builder
   <models.builder> --second <models.second-reviewer>`. Exit 1: stop and ask for another model.
5. **Status.** Read `<I>/status/review-work.json`. When it names a step, say where the last run stopped and resume
   there. Rewrite it after every step (`step`, `head`, `pr`, `verdict`), and keep `posted` and `last` as the post step
   wrote them. Then `python3 <S>/run_check.py start --command review-work --issue-dir <I> [--depth <the level typed>]`
   (S11). It writes `<W>/depth.json`; `highest` there is the depth of this review, raised when one task is risky (S12).
   Not `ok`: say its `plain` line and stop.

## Step 1: Check before anything leaves the machine (S1)

`python3 <C>/scripts/precheck.py --todo tasks/todo.md [--only <ids>] > <W>/precheck.json`

Exit 1: push nothing, and tell the person each `problems` line in plain words: commit or set aside the changes, or
finish the open tasks with `/build-work` (or name the part to review). Exit 2: stop and say what cannot be read. Keep
`base`, `merge_base`, `head` and `left_out` for the steps below.

## Step 2: The self-review and the body (S2)

1. Use the `assess-pr` skill with `pages`, `merge_base`, `tasks/todo.md` and `out: <W>/self-review.md`. Its checklist
   informs the people who read the pull request; it never decides the verdict and no reviewer sees it.
2. `python3 <C>/scripts/pr_body.py --plan tasks/plan.md --todo tasks/todo.md --issue <n> [--only <ids>] --self-review
   <W>/self-review.md --out <W>/pr-body.md` Exit 1 (no title, a plan of another issue): stop and say so. Keep `title`
   and `criteria`.

## Step 3: Push and open the pull request (S2, S6)

Use the `open-pr` skill with `title`, `body_file: <W>/pr-body.md`, `base` and `out: <W>/pr.json`. It pushes the branch
and opens the one pull request, or updates the open one, on GitHub or GitLab as `platform` says. A failure: stop and show
the host's message. `on_target: false`: tell the person the open pull request points at another base, and go on.
`pushed: false` with a `note` (no git remote; with `platform: local` the pull request is a file in the project): tell the
person that line and go on (S10). Tell the person its address now.

## Step 4: What the reviewers receive (S3, S14, S16)

1. `python3 <C>/scripts/reviewer_inputs.py --merge-base <merge_base> --criteria <criteria, comma-separated> --pr
   <pr.json number> --issue-dir <I> --depth-file <W>/depth.json --out-dir <W>/inputs` writes the diff with no commit
   message, the touched files, the feature pages, the design and the constraints, and leaves out `.garura/` and
   `tasks/`. Name any `missing_pages` in the run record, never a guess. `not_reviewed` counts the files Garura's own
   install laid, which no reviewer, scan or guard reads (S14); tell the person. `round: again` is a second review of
   this pull request (S16): the reviewers get its must-fix findings to check and what changed since. With `deeper` (the
   last verdict was shallower) they get the whole change again; say so. `nothing_new: true`: stop and say its `error`.
2. **The practice pages (S18).** `start` copied the pages this run must have to `<W>/pages/`; when it is not `ok`,
   tell the person its `plain` line and stop. Run `python3 <S>/gather.py brief --command review-work --issue-dir <I>`,
   start the `context-gatherer` agent with the `prompt` line it prints and no other word, and wait for it: it adds the
   pages this work needs. Give `<W>/pages/` to each skill as `pages`, and read no other context.
3. **The mechanical scan:** the `check-pr-quality` skill with `pages`, `diff_path: <W>/inputs/change.diff`,
   `changed_paths: <W>/inputs/touched.txt`, `out_dir: <W>/scan`. Then `python3 <C>/scripts/reviewer_inputs.py --hints
   <W>/scan/findings.json --out-dir <W>/inputs` gives the reviewers its matches, as places to confirm or dismiss (S14).
4. **The floor guard**, always on the whole change: `python3 .claude/skills/_shared/floor_guard.py --base <merge_base>
   --out <W>/floor.json`. Keep its exit code (2 means it could not run).

## Step 5: Review, all at once (S3, S8)

Start every reviewer in one message (`<W>/pages/standards/rules/concurrent-fanout.md`), each in a fresh context, on
`models.reviewer`, and wait for all before Step 6. None reads another's answer.

- **Who.** Light: the `code-reviewer` alone. Standard: all three. Deep: all three, and a second `code-reviewer` with its
  own brief on `models.second-reviewer`, saved to `<W>/second.json` (S12). Write each one's brief, with the commit `head`:
  `python3 <S>/agent_brief.py --agent <name> --job review --run <W> --input "the change and what it must meet"=<W>/inputs --say "The commit: <head>. Start from inputs.json; scan.json holds the scan's matches."`
  Start each with the `prompt` line it prints and no other word: never the self-review, the pull request's text, a
  commit message, a run record, another reviewer's answer or anything from `<I>/eval/`.
- **Answers.** Save each as it came to `<W>/code.json`, `<W>/security.json`, `<W>/coverage.json`.
  An agent that returns no JSON gets one retry; then its file stays missing.

## Step 6: Merge and decide (S4, S7, S9, S14, S15, S16)

```
python3 <C>/scripts/merge_findings.py merge --code <W>/code.json --security <W>/security.json \
  --coverage <W>/coverage.json --floor <W>/floor.json --floor-exit <code> --quality <W>/scan/findings.json \
  --criteria <criteria> --inputs <W>/inputs/inputs.json --issue <n> --head <head> \
  --reviewer-model <models.reviewer> --builder-model <models.builder> --depth-file <W>/depth.json \
  [--second <W>/second.json --second-model <models.second-reviewer>] --out <W>/review.json --comment-out <W>/comment.md
```

It merges the same problem found by several reviewers into one finding with the worst label and every finder named (S9),
and gives each an id that later reviews keep. A scan match no reviewer reported goes under "Worth a look" (S14). A
missing or weak test is Required only for a criterion that no test guards (S15). In a second review a new finding on
lines unchanged since is Optional, unless Critical or this review is deeper (S16). Then it decides: any Critical or
Required, a floor-guard hit or an uncovered criterion that no person accepted is changes requested; else approve (S4).
Exit 2 (a report missing or unreadable, a floor guard that could not run): there is no verdict; post nothing, and stop
and tell the person which reviewer or check failed (S7). Never write or change a verdict by hand.

## Step 7: The person's stop

With `human.review-work: on`, write the page by `_shared/asking-a-person.md` to `<W>/stop-draft.md`: the verdict and
why, the worst problems, what nobody checked at this depth, and a link to the comment. Run `python3 <S>/stop_page.py
--command review-work --issue-dir <I> --draft <W>/stop-draft.md`, show `<W>/stop.md` exactly as it is and wait for an
explicit yes (S13); the person may add a note above the comment but not change the verdict. Record it: `python3
<S>/run_check.py stop --command review-work --issue-dir <I> --answer "<their words, as typed>"`, or `--skipped` with it
`off`. The verdict is posted either way.

## Step 8: Post it once, never merge (S5, S6)

`python3 <C>/scripts/merge_findings.py post --comment <W>/comment.md --head <head> --pr <pr.json number> --status <I>/status/review-work.json`

It posts once for each commit, and again only when a rerun went deeper.

## Step 9: Record the run

Write `<I>/runs/review-work-<YYYYMMDD-HHMM>.md`: the issue, the part reviewed and the tasks left out, the pull request
and whether it was opened or updated, each reviewer's model and count of findings, the floor guard's result, the verdict
and its reasons, the stop (taken or skipped), and what is left open. Close the run: `python3 <S>/run_check.py check
--command review-work --issue-dir <I> --record <that file>` (S11). It sets the status to `done` only when every step
left its output and no reviewer opened what it may not see. Not `ok`: do the step it names and run it again; what cannot
be put right leaves the run **incomplete**, and the reply says what is missing. Never write `done` by hand. Commit it
alone through the `commit-files` skill (`docs(runs): review-work run for #<n>`), then push it with `open-pr`'s `push`.

Reply in plain words: the verdict and why, worst problem first, then the pull request's address. After an approval,
`/merge-work` comes next. After changes requested, give the two ways on for each must-fix finding, by its id (S17):
fix it (`/fix-work --finding <ids>`, then `/review-work`), or accept it as it is (`/review-work --accept <ids> --reason
"<why>"`, with `--until <date>` for a weakened quality bar). The choice is theirs.

## Accept a finding (S17)

`/review-work --accept <F1,F2|all> --reason "<why>" [--until <date>]` is the person's own decision. Never make it
for them: with no reason, ask for one.

1. `python3 <S>/run_check.py start --new --command review-work --issue-dir <I>`
2. `python3 <S>/accept_findings.py --pr <the pull request> --issue <n> --issue-dir <I> --accept <ids|all> --reason
   "<their words, as typed>" [--until <date>] --out <W>/accept.json`. It records who, when and why on the pull request and
   in `<I>/runs/accepted.md`. Exit 1: tell the person its `plain` line and stop; nothing was accepted.
3. Write and close the run record as in Step 9. Reply with what is accepted, that it stays owed (`/view-work` and the UAT
   sign-off show it), and what comes next: the ids in `left`, else `/merge-work`.

## Boundaries

- Never push or open anything before Step 1 passes; never force-push.
- Never merge, approve or close the pull request, or commit the status file. Hand no reviewer another's findings, the
  author's reasoning or the eval.

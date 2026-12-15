---
name: review-work
description: Put an issue's finished, committed work up for review and give it a verdict - check the tree is clean, every task in its task list is ticked (or the person named the part to review) and the branch is ahead of its base; push the branch and open its one pull request (or update it) with a body built from the plan that closes the issue; then start one to four reviewers at once (three at standard) in fresh contexts - a code reviewer on five questions, a security auditor and a coverage reviewer for the promised criteria - plus the floor guard and the mechanical scan, whose matches are only hints; merge their findings, decide by rule (any Critical or Required, a floor-guard hit or an uncovered criterion that no person accepted means changes requested) and post one plain-words comment, worst first. A second review checks only the last findings and what changed since, or the whole change when it goes deeper. With --accept, records that a person accepts findings as they are, with the reason, and keeps them as owed. Never merges. GitHub or GitLab. Step 6 of doneness, reviewed. Use when someone types /review-work, says "review it" or "raise the PR", or build-work has finished the tasks.
user-invocable: true
argument-hint: "[--depth light|standard|deep] [#issue] [only <task ids>] | --accept <F1,F2|all> --reason \"<why>\" [--until <date>]"
---
# /review-work

The work is built and committed. This command puts it up as one pull request and asks reviewers who did not write it
whether it may merge. What it must do and never do is in `reference/ice.md`. With `--accept`, go to "Accept a finding"
at the end: nothing is reviewed. `<C>` is this command's folder (`.claude/skills/review-work/`), `<S>` is
`.claude/skills/_shared/`, `<I>` the issue's folder (`.garura/project/issues/<issue>/`), `<W>` the run's folder
`<I>/context/review-work/`; `<specs>`, `<evidence>`, `<review>` and the other places are the paths `start` prints in
`places`. Nothing here ever comes from `<evidence>/eval/`.

## Step 0: Start

1. **Issue.** The `#n` typed, else the number in the branch name (`feature/<n>-...`). With neither, stop: a pull request
   must close an issue, so `/shape-work` comes first.
2. **Part.** `only 1,2`, or the person saying which tasks to review, gives the part (`--only`); else the whole list.
3. **Start**, in one call (S11): `python3 <S>/run_check.py start --command review-work [--issue <n typed>] [--depth <the
   level typed>]`. It prints the issue's folder as `issue_dir`, copies the practice pages to `<W>/pages/`, and prints
   `stop`, `models` and the settings, and in `depth` what they come to: work by these and never decide one yourself
   (S12). Not `ok`: say its `plain` line and stop.
4. **Models (S8).** `python3 <C>/scripts/merge_findings.py models --reviewer <models.reviewer> --builder
   <models.builder> --second <models.second-reviewer>`. Exit 1: stop and ask for another model.

## Step 1: Check before anything leaves the machine (S1)

`python3 <C>/scripts/precheck.py --todo <specs>/todo.md [--only <ids>] > <W>/precheck.json`

Exit 1: push nothing, and tell the person each `problems` line in plain words: commit or set aside the changes, or
finish the open tasks with `/build-work` (or name the part to review). Exit 2: stop and say what cannot be read. Keep
`base`, `merge_base`, `head` and `left_out` for the steps below.

## Step 2: The self-review and the body (S2)

1. Use the `assess-pr` skill with `pages`, `merge_base`, `<specs>/todo.md` and `out: <W>/self-review.md`. Its checklist
   informs the people who read the pull request; it never decides the verdict and no reviewer sees it.
2. `python3 <C>/scripts/pr_body.py --plan <specs>/plan.md --todo <specs>/todo.md --issue <n> [--only <ids>] --self-review
   <W>/self-review.md --out <W>/pr-body.md` Exit 1 (no title, a plan of another issue): stop and say so. Keep `title`
   and `criteria`.

## Step 3: Push and open the pull request (S2, S6)

Use the `open-pr` skill with `title`, `body_file: <W>/pr-body.md`, `base` and `out: <W>/pr.json`. It pushes the branch
and opens the one pull request, or updates the open one, on GitHub or GitLab as `tracker.platform` says. A failure: stop and
show the host's message. `on_target: false`: tell the person the open pull request points at another base, and go on.
`pushed: false` with a `note` (no git remote; with `tracker.platform: local` the pull request is a file in the project), or `notice`
(the config still says `none`): tell the person that line and go on (S10). Tell the person its address now.

## Step 4: What the reviewers receive (S3, S14, S16)

1. `python3 <C>/scripts/reviewer_inputs.py --merge-base <merge_base> --criteria <criteria, comma-separated> --pr
   <pr.json number> --issue-dir <I> --depth-file <W>/depth.json --out-dir <W>/inputs` writes the diff with no commit
   message, the touched files, the feature pages, the design and the constraints, and leaves out the rest of
   `.garura/`: the issue's folder and Garura's own files. Tell the person any `missing_pages`, never a guess. `not_reviewed` counts the files Garura's own
   install laid, which no reviewer, scan or guard reads (S14); tell the person. `round: again` is a second review of
   this pull request (S16): the reviewers get its must-fix findings to check and what changed since. With `deeper` (the
   last verdict was shallower) they get the whole change again; say so. `nothing_new: true`: stop and say its `error`.
   `risky` names a folder, `<W>/inputs/risky`, when only the risky tasks get more than one reviewer (S12).
2. **The gatherer (S18).** Start the `context-gatherer` agent with the `gather` line that script prints, at `gather_effort`, and no other
   word, and wait for it: it adds the pages this work needs. Give `<W>/pages/` to each skill as `pages`, and read no
   other context.
3. **The mechanical scan:** the `check-pr-quality` skill with `pages`, `diff_path: <W>/inputs/change.diff`,
   `changed_paths: <W>/inputs/touched.txt`, `out_dir: <W>/scan`. Then `python3 <C>/scripts/reviewer_inputs.py --hints
   <W>/scan/findings.json --out-dir <W>/inputs` gives the reviewers its matches, as places to confirm or dismiss (S14).
4. **The floor guard**, on the whole change. With `checks.quality-guard` on `off`, skip it and leave `--floor` out of
   Step 6: the comment says nobody looked, and it stays owed (S4). Else: `python3 .claude/skills/_shared/floor_guard.py
   --base <merge_base> --out <W>/floor.json`. Keep its exit code (2 means it could not run).

## Step 5: Review, all at once (S3, S8)

Start every reviewer in one message (`<W>/pages/standards/rules/concurrent-fanout.md`), each in a fresh context, on
`models.reviewer`, and wait for all before Step 6. None reads another's answer.
- **Who (S12).** `checks.code-reviewers` says it. `1`: the `code-reviewer` alone. `3`: all three. `4`: all three, and a
  second `code-reviewer` with its own brief on `models.second-reviewer`, saved to `<W>/second.json`. With `risky`, the
  `code-reviewer` reads the whole change, and the security auditor and the coverage reviewer read `<W>/inputs/risky` in
  place of `<W>/inputs`. Write each one's brief, with the commit `head`:
  `python3 <S>/agent_brief.py --agent <name> --job review --run <W> --input "the change and what it must meet"=<W>/inputs --say "The commit: <head>. Start from inputs.json; scan.json holds the scan's matches."`
  Start each with the `prompt` line it prints and no other word, at the `effort` it prints (the Agent tool's `effort`):
  never the self-review, the pull request's text, a commit message, a run record, another reviewer's answer or anything
  from `<evidence>/eval/`.
- **Answers.** Save each as it came to `<W>/code.json`, `<W>/security.json`, `<W>/coverage.json`. An agent that returns
  no JSON gets one retry; then its file stays missing.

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

With `stop` on, write the page by `_shared/asking-a-person.md` to `<W>/stop-draft.md`: the verdict and why, the worst
problems, what nobody checked, and a link to the comment. Show it exactly as it is and wait for an explicit yes (S13). Before they see it, run `python3 <S>/stop_page.py
--command review-work --issue-dir <I> --draft <W>/stop-draft.md` and show `<W>/stop.md`. Record the yes: `python3 <S>/run_check.py stop --command review-work --issue-dir <I> --answer "<their words, as
typed>"`. The verdict is posted either way.

## Step 8: Post it once, never merge (S5, S6)

`python3 <C>/scripts/merge_findings.py post --comment <W>/comment.md --head <head> --pr <pr.json number> --status <checkpoint>/review-work.json`
It posts once for each commit, and again only when a rerun went deeper.

## Step 9: Close the run (S11)

What `evidence` says decides what is written:
- `off`: nothing. The verdict is on the pull request.
- `summary`: `python3 <S>/run_check.py check --command review-work --issue-dir <I> --summary "<at most 100 words: the
  verdict, why, what is left open>"` writes the run record and checks the run. Not `ok`: do the step it names and run it
  again, else the run is **incomplete** and the reply says so.
- `full`: the status after each step (`step`, `head`, `pr`, `verdict`; keep `posted` and `last`) and the run record, by
  `_shared/keeping-records.md`: the part reviewed and the tasks left out, the pull request, each reviewer's model and
  count of findings, the floor guard's result, the verdict and its reasons, the stop, and what is left open.

When `<evidence>` or `<review>` changed, commit them alone through the `commit-files` skill (`docs(runs): review-work run for #<n>`),
then push it with `open-pr`'s `push`.

Reply in plain words: the verdict and why, worst problem first, then the pull request's address. After an approval,
`/merge-work` comes next. After changes requested, give the two ways on for each must-fix finding, by its id (S17): fix
it (`/fix-work --finding <ids>`, then `/review-work`), or accept it as it is (`/review-work --accept <ids> --reason
"<why>"`, with `--until <date>` for a weakened quality bar). The choice is theirs.

## Accept a finding (S17)

This is the person's own decision. Never make it for them: with no reason, ask for one.
1. `python3 <S>/run_check.py start --new --command review-work --issue-dir <I>`
2. `python3 <S>/accept_findings.py --pr <the pull request> --issue <n> --issue-dir <I> --accept <ids|all> --reason
   "<their words, as typed>" [--until <date>] --out <W>/accept.json`. It records who, when and why on the pull request
   and in `<review>/accepted.md`. Exit 1: tell the person its `plain` line and stop; nothing was accepted.
3. Close the run as in Step 9. Reply with what is accepted, that it stays owed (`/view-work` and the UAT sign-off show
   it), and what comes next: the ids in `left`, else `/merge-work`.

## Boundaries

- Never push or open anything before Step 1 passes; never force-push.
- Never merge, approve or close the pull request, or commit the status file.

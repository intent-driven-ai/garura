---
name: review-work
description: Put an issue's finished, committed work up for review and give it a verdict - check the tree is clean, every task in its task list is ticked (or the person named the part to review) and the branch is ahead of its base; push the branch and open its one pull request (or update it) with a body built from the plan that closes the issue; then start one to four reviewers at once (three at standard) in fresh contexts - a code reviewer on five questions, a security auditor and a coverage reviewer for the promised criteria - each asking the context for what its role must know, plus the floor guard and the mechanical scan, whose matches are only hints; merge their findings, decide by rule (any Critical or Required, a floor-guard hit or an uncovered criterion that no person accepted means changes requested) and post one plain-words comment, worst first. A second review checks only the last findings and what changed since, or the whole change when it goes deeper. With --accept, records that a person accepts findings as they are, with the reason, and keeps them as owed. Never merges. GitHub or GitLab. Step 6 of doneness, reviewed. Use when someone types /review-work, says "review it" or "raise the PR", or build-work has finished the tasks.
user-invocable: true
model: sonnet
argument-hint: "[<product>] [--code <repository>] [--depth light|standard|deep] [--rc] [#issue] [only <task ids>] | --accept <F1,F2|all> --reason \"<why>\" [--until <date>]"
---
# /review-work

The work is built and committed. This command puts it up as one pull request and asks reviewers who did not write it
whether it may merge. It holds the workflow: which script runs, which reviewer starts, where it stops for the person.
The reviewers review, each asking the context for what its role must know; scripts do the rest, and the verdict is
decided by rule in a script. Read no page of the change, the product or the context yourself, and judge nothing. What
it must do and never do is in `reference/ice.md`. With `--accept`, go to "Accept a finding" at the end.

`<C>` is this command's folder (`.claude/skills/review-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's
folder, `<W>` the run's folder `<I>/context/review-work/`; `<specs>`, `<evidence>`, `<review>` and the other places are
the paths `start` prints in `places`. Nothing here ever comes from `<evidence>/eval/`.

## Step 0: Start

1. **Issue.** The issue typed (#12 or PAY-123), else the one in the branch name (`feature/<n>-...`), else, with `code:` in the config, the one this session works on (start finds it). With none, stop: a pull request
   must close an issue, so `/shape-work` comes first.
2. **Part.** `only 1,2`, or the person saying which tasks to review, gives the part (`--only`); else the whole list.
3. **Start**, in one call (S11): `python3 <S>/run_check.py start --command review-work [--issue <n typed>] [--product <the
   product typed first>] [--depth <the level typed>] [--rc, when typed] [--code <the repository typed>]`. It prints `product` (the one typed, else the issue's, else the only
   one), the issue's folder as `issue_dir`, `stop`, `models` and the settings, and in `depth` what they come to: work by
   these and never decide one yourself (S12). Not `ok`: say its `plain` line and stop. `repository`, or `needs: code`: the code is not here, so first read `<S>/code-apart.md`.
4. **Models (S8).** `python3 <C>/scripts/merge_findings.py models --reviewer <models.reviewer> --builder
   <models.builder> --second <models.second-reviewer>`. Exit 1: stop and ask for another model.

## Step 1: Check before anything leaves the machine (S1)

`python3 <C>/scripts/precheck.py --issue-dir <I> --todo <specs>/todo.md [--only <ids>] > <W>/precheck.json`

Exit 1: push nothing, and tell the person each `problems` line in plain words: commit or set aside the changes, or
finish the open tasks with `/build-work` (or name the part to review). Exit 2: stop and say what cannot be read. Keep
`base`, `merge_base`, `head` and `left_out` for the steps below. `fix: true`: it came from `/fix-work`, with no plan and no task list, and goes on without them. Say `no_notes` to the person when it holds a line, and go on.

## Step 2: The self-review and the body (S2)

1. `python3 <C>/scripts/self_review.py --issue-dir <I> --merge-base <merge_base> --issue <n> --out <W>/self-review.md`. Its checklist
   informs the people who read the pull request; it never decides the verdict and no reviewer sees it.
2. `python3 <C>/scripts/pr_body.py --issue-dir <I> --plan <specs>/plan.md --todo <specs>/todo.md --merge-base <merge_base> --issue <n> [--only <ids>] --self-review
   <W>/self-review.md --out <W>/pr-body.md` Exit 1 (no title, a plan of another issue): stop and say so. Keep `title`
   and `criteria`.

## Step 3: Push and open the pull request (S2, S6, S10)

`python3 <C>/scripts/review_run.py open --issue-dir <I> --title "<title>" --base <base> --body-file <W>/pr-body.md`
pushes the branch and opens the one pull request, or updates the open one, as `tracker.platform` says, into
`<W>/pr.json`. Not `ok`: stop and show the host's message. `on_target: false`: tell the person the open pull request
points at another base, and go on. `pushed: false` with a `note`, or a `notice`: tell the person that line and go on.
Tell the person its address now.

## Step 4: What the reviewers receive (S3, S14, S16)

1. `python3 <C>/scripts/reviewer_inputs.py --merge-base <merge_base> --criteria <criteria, comma-separated> --pr
   <pr.json number> --issue-dir <I> --depth-file <W>/depth.json --out-dir <W>/inputs` writes the diff with no commit
   message, the touched files, the feature pages, the design and the constraints, and leaves out the rest of
   `.garura/`. Tell the person any `missing_pages`, never a guess, and `not_reviewed`, the files Garura's own install
   laid (S14). `round: again` is a second review (S16): the reviewers get the last must-fix findings and what changed
   since; with `deeper` they get the whole change again, and you say so. `nothing_new: true`: stop and say its `error`.
   `risky` names `<W>/inputs/risky` when only the risky tasks get more than one reviewer (S12). Say its `tests` line: the
   tests the reviewers run, by `checks.test-scope`, those of what the change touched or the whole suite at `--rc` (S12).
2. **The mechanical scan**, a script: `python3 <C>/scripts/reviewer_inputs.py --scan --issue-dir <I> --out-dir
   <W>/inputs`. Its matches go to the reviewers as places to confirm or dismiss (S14). Not `ok`: stop and say its `error`;
   a scan that could not run is never a clean one.
3. **The floor guard**, on the whole change. With `checks.quality-guard` on `off`, skip it and leave `--floor` out of
   Step 6: the comment says nobody looked, and it stays owed (S4). Else: `python3 <S>/floor_guard.py --issue-dir <I> --base
   <merge_base> --out <W>/floor.json`. Keep its exit code (2 means it could not run).

## Step 5: Review, all at once (S3, S8, S12, S18)

Start every reviewer in one message, each a new agent in a fresh context, on `models.reviewer`, and wait for all
before Step 6. None reads another's answer, and none is ever woken again: a later review starts new ones.
- **Who.** `checks.code-reviewers` says it. `1`: the `code-reviewer` alone. `3`: all three. `4`: all three, and a
  second `code-reviewer` with job `second-review`, on `models.second-reviewer`. With `risky`, the `code-reviewer`
  reads the whole change, and the security auditor and the coverage reviewer read `<W>/inputs/risky` in place of
  `<W>/inputs`. Write each one's brief, with the commit `head`:
  `python3 <S>/agent_brief.py --agent <name> --job <review or second-review> --run <W> --input "the change and what it must meet"=<W>/inputs --say "The commit: <head>. Start from inputs.json; scan.json holds the scan's matches."`
  Start each with the `prompt` line it prints and no other word, at the `effort` it prints (the Agent tool's `effort`):
  never the self-review, the pull request's text, a commit message, a run record, another reviewer's answer or anything
  from `<evidence>/eval/`. Each asks the context for what its role must know and hands its findings in, itself.
- **What they handed in.** `python3 <C>/scripts/review_run.py reports --issue-dir <I>` writes each reviewer's report.
  Exit 2 with `stopped`: there is no verdict; say its `plain` line and stop (S7). A reviewer that handed in nothing is
  started once more, new, with the same line; then its report stays missing.

## Step 6: Merge and decide (S4, S7, S9, S14, S15, S16)

```
python3 <C>/scripts/merge_findings.py merge --code <W>/code.json --security <W>/security.json \
  --coverage <W>/coverage.json --floor <W>/floor.json --floor-exit <code> --quality <W>/scan/findings.json \
  --criteria <criteria> --inputs <W>/inputs/inputs.json --issue <n> --head <head> \
  --reviewer-model <models.reviewer> --builder-model <models.builder> --depth-file <W>/depth.json \
  [--second <W>/second.json --second-model <models.second-reviewer>] --out <W>/review.json --comment-out <W>/comment.md
```

It merges the same problem found by several reviewers into one finding with the worst label and every finder named (S9), lists
a scan match no reviewer reported under "Worth a look" (S14), makes a missing test Required only for a criterion no test
guards (S15), and in a second review lowers a new finding on unchanged lines to Optional unless it is Critical or the review
is deeper (S16). Then it decides by rule (S4). Exit 2 (a report missing or unreadable, a floor guard that could not run):
there is no verdict; post nothing, and say which reviewer or check failed (S7). Never write or change a verdict by hand.

## Step 7: The person's stop (S13)

With `stop` on: `python3 <C>/scripts/review_run.py page --issue-dir <I> --issue <n>` writes the page, in the shape of
`_shared/asking-a-person.md`, to `<W>/stop-draft.md`; `python3 <S>/stop_page.py --command review-work --issue-dir <I> --draft <W>/stop-draft.md` checks
it. Show `<W>/stop.md` exactly as it is and wait for an explicit yes. Record it: `python3 <S>/run_check.py stop --command
review-work --issue-dir <I> --answer "<their words, as typed>"`. The verdict is posted either way.

## Step 8: Post it once, never merge (S5, S6)

`python3 <C>/scripts/merge_findings.py post --issue-dir <I> --comment <W>/comment.md --head <head> --pr <pr.json number> --status <checkpoint>/review-work.json`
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

Then `python3 <C>/scripts/review_run.py keep --issue-dir <I> --issue <n>` commits `<evidence>` and `<review>` alone and
pushes the branch. Not `ok`: say its `plain` line.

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

- Never push or open anything before Step 1 passes; never force-push. Never merge, approve or close the pull request, or commit the status file.
- Never do a reviewer's work when it fails: start it again, or say what failed.

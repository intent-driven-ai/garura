---
name: merge-work
description: Take an issue's finished work from the branch to its base with one command and one yes. A script finds every file left uncommitted, and the ones that belong to the work are committed; a file nobody can place is asked about once, and a secret is never committed. A commit with no approving verdict is reviewed first, the way /review-work does it; when the review asks for changes the run stops and says what to fix. Then one page shows what lands, the verdict, what nobody checked, what is owed and the rollback plan, and waits for the person's yes (human.merge-work, on by default). It merges in the project's style (squash by default), recovers from a host error by reading the pull request's state again, keeps the rollback plan with the real merge commit in it, pulls the base, deletes the branch here and on the remote, closes the issue and checks that the tree is clean. The person may accept a finding by name, with a reason, and the merge goes on with it kept as owed. Never fixes a finding, never force-pushes; never merges with failing checks, a conflict or a must-fix finding no one accepted. Step 6 of doneness, merged. Use when someone types /merge-work, says "merge it", "land it" or "we are done, get it in", or build-work has finished the tasks.
user-invocable: true
model: sonnet
argument-hint: "[--depth light|standard|deep] [#issue] [pull request number]"
---
# /merge-work

Finished code goes from the branch to its base here: nothing left uncommitted, a review when it has none, one page, one
yes, and the merge. Every check and every git or tracker call is a script, so the same change gets the same answer each
time. The practice pages it needs are copied by script and there is none to choose, so no gatherer starts (S15). What
the command must do and never do is in `reference/ice.md`.

`<C>` is this command's folder (`.claude/skills/merge-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's
folder, `.garura/project/issues/<n>/`, and `<W>` is `<I>/context/merge-work/`. `<specs>`, `<evidence>`, `<review>` and
the other places are the paths `start` prints in `places`.

## Step 1: Start (S8, S9)

One call: `python3 <S>/run_check.py start --command merge-work [--issue <n typed>] [--depth <the level typed>]` (S12).
It finds the issue (the number typed, else the branch's) and prints its folder as `issue_dir`, `stop` (on unless the
project turned `human.merge-work` off) and `evidence`. Not `ok`: tell the person its `plain` line and stop.

## Step 2: Nothing left behind (S17)

1. `python3 <C>/scripts/left_behind.py sort --issue-dir <I> --out <W>/left.json`
   - Not `ok`: a file looks like a secret, or the checkout is on the base. Tell the person its `plain` line and stop;
     nothing was committed. Never print what is in such a file, and never commit it.
   - `unsure` is not empty: do what `reference/left-behind.md` says, one short question a file, and only then go on.
2. Commit `work` through the `commit-files` skill with `pages: <W>/pages/`, a commit for each of `groups`: a task's code
   and tests together (`feat` or `fix`, named after the task), the documents, the plan, the records (`docs(runs)`).
   With nothing uncommitted, say nothing about it.
3. `python3 <C>/scripts/left_behind.py check --issue-dir <I> --out <W>/clean.json`. Not `ok`: stop and name the files.

## Step 3: Review it, when it has no verdict (S18)

`python3 <C>/scripts/ready_check.py need [--pr <number typed>] --issue-dir <I> --out <W>/need.json`. Say its `why`.

- `review: true`: open `<C>/../review-work/SKILL.md`, the steps of `/review-work`, and do every one, from Step 0 to Step
  9, as a run of its own: its own start (with the depth typed here), working folder, briefs, models, stop and record.
  Only its reply is left out. Nothing of this run goes into a brief. When it stops, this run stops with the same words.
- `review: false`: this exact commit has its verdict. Go on.

## Step 4: Is it ready? (S1, S2, S14)

`python3 <C>/scripts/ready_check.py check --pr <pr> --issue-dir <I> --out <W>/ready.json`
(a verdict stays good when only its run records or merges of the base came after it, S11; say each line of `notes`: it
names a verdict, an acceptance or an approval that does not count, and why)

- Exit 0: ready. Go on.
- **The review asked for changes** (`must_fix`; S19). This command fixes nothing. With `stop` on (`needs_acceptance`), the
  page of Step 5 says so first and gives the two ways on. With it off, stop here: say in plain words what must be fixed,
  then `/fix-work --finding <ids>` and `/merge-work` again, or `/review-work --accept`.
- `already_merged: true`: go to Step 6 (S9).
- `behind: true` and no blocker, or only must-fix findings: the base moved on (S2). `python3 <C>/scripts/ready_check.py
  update --pr <pr>` merges the base into the branch and pushes it, never with force. A conflict stops the run: say which
  base, and that the person resolves it. Then `python3 <C>/scripts/ready_check.py wait --pr <pr>`, and `check` again.
- Any other blocker (S1): stop and merge nothing. Say each in plain words, worst first, with what to do: failing checks,
  `/fix-work`; an open task or checkpoint in `<specs>/todo.md` (read by `_shared/tasks.py`), `/build-work`; a conflict,
  merge the base and resolve it; a branch not pushed, the `open-pr` skill's `push`, then `check` again.
- Exit 2: stop; the check could not run. Never read it as ready.

## Step 5: One page, one yes (S3, S13, S16)

`python3 <C>/scripts/merge_run.py plan --pr <pr> --issue-dir <I> > <W>/plan.json`. Show any line in its `notes`.

- **`stop` is `on`** (the default): write the page by `_shared/asking-a-person.md` ("The page at a stop") to
  `<W>/stop-draft.md`: that this change lands on the base and what it delivers, in the product's words; the pull request,
  the commits and files in brief, the style; the verdict and the checks; each line of `nobody_checked`, or that nothing
  was left out; each line of `owed` (a finding already accepted, a quality guard that was off); and `rollback.page` as it
  is, before "## Open questions", with a link to `rollback.file` under "## Full files". Run `python3 <S>/stop_page.py
  --command merge-work --issue-dir <I> --draft <W>/stop-draft.md`, show `<W>/stop.md` exactly as it is, and
  wait for their explicit yes. "Sounds good" or "whatever you think" is not a yes; ask again.
- **`off`**: the stop is skipped, with no page; go on.

Record the yes: `python3 <S>/run_check.py stop --command merge-work --issue-dir <I> --answer "<their words, as typed>"`.
Step 6 writes it into `<evidence>/approvals.md` on the base.

**When the review asked for changes (S14, S19)**, the page says so in its first part and lists, for each finding in
`must_fix`, its id, what is wrong and what could happen if it lands as it is. Then the two ways on:
- fix them: this run ends here. `/fix-work --finding <ids>`, then `/merge-work` again, which reviews the fixes;
- accept them and merge now. Say exactly what to type: "accept F1, F2 because <why>", with "until <YYYY-MM-DD>" at the
  end when `needs_end_date` is true for one. They stay owed, in `/view-work` and at the UAT sign-off.

"Approved" or "yes" alone accepts nothing: say again what to type. Never fill in an id or a reason for them. Then:
1. `python3 <S>/accept_findings.py --pr <pr> --issue <n> --issue-dir <I> --from-stop <W>/run.json --out <W>/accept.json`
   records it on the pull request and in `<review>/accepted.md`. Exit 1: tell the person its `plain` line and ask again.
2. `python3 <C>/scripts/ready_check.py wait --pr <pr>`, then `check --pr <pr> --issue-dir <I> --out
   <W>/ready-after.json`. Merge only on exit 0. Findings in `left`: the person fixes or accepts those too, or it ends.

## Step 6: Merge (S4, S5, S6, S7, S9, S16)

Time passed since the first check? Check once more, into `<W>/ready-after.json` and never over `<W>/ready.json`, which
is what the person said yes to. Not ready any more: go back to Step 4.

`python3 <C>/scripts/merge_run.py merge --pr <pr> --issue <n> --issue-dir <I> > <W>/merge.json`

It merges in the project's style, and only the commit the newest ready check read: with no such check, one that was not
ready or one of an older head it merges nothing, and nothing while the stop is on and no yes to this page is on record
(S3, S4). After an error from the host it reads the pull request's state again: merged means it recovered and goes on,
still open means it stops with the host's words and deletes nothing (S5). It records the merge commit the host gives,
never an empty one (S5), pulls the base (in the other worktree when it is checked out there), deletes the branch here and
on the remote when all its commits landed (one with later commits is kept and named), and closes the issue when `Closes
#n` did not (S6). It keeps the rollback plan with the real merge commit in it, in `<evidence>/rollback.md` and on
the pull request, at every value of `evidence` (S16). No push in it carries a force flag (S7). With no git remote it
merges here, pulls and pushes nothing, and deletes only the local branch (S10); tell the person each line of `notes`. On
a pull request that was merged already it merges nothing twice and finishes what is left (S9).

- `ok: true`: go on. `merged: false`: stop and show its `plain` line; the person decides whether to run again.
- `merged: true` with `problems`: go on, and name each in the reply.

Files set aside in Step 2 go back now: `python3 <C>/scripts/left_behind.py back --issue-dir <I>`. Then `check --issue-dir
<I> --out <W>/clean-after.json`: the tree is clean, apart from what the person left out (S17).

## Step 7: Close the run (S8, S12)

What `evidence` says decides what is written:
- `off`: nothing. The merge, the verdict, the approval and the rollback plan are on record already.
- `summary`: `python3 <S>/run_check.py check --command merge-work --issue-dir <I> --summary "<at most 100 words: what
  landed, the merge commit id, what is still owed>"` writes the run record and checks the run. Not `ok`: do the step it
  names and run it again, else the run is **incomplete** and the reply says so.
- `full`: after each step `python3 <C>/scripts/merge_run.py status --issue-dir <I> --step <step> [--set key=value ...]`,
  and the run record, by `_shared/keeping-records.md`: what was committed and left out, whether it was reviewed here, the
  verdict and its commit, the checks, the person's yes or the skipped stop, what they accepted and why, the style, the
  merge commit id, whether it recovered from a host error, what was deleted and closed, and what is left open.

At `summary` and `full`, commit the record on the base and push it, never with force: `python3 <C>/scripts/merge_run.py
record --issue-dir <I> --record <file> --issue <n>`. A refused push, or no remote, leaves it committed here; say so.

Reply in plain words first: what landed and where, that the branch is gone and the issue is closed, what is still owed,
the command that rolls it back and where the plan is, and that `/validate-work` comes next. Paths and ids go after.

## Boundaries

- Never merge with failing or running checks, a conflict, an open task, no verdict on the head, or a must-fix finding
  the person has neither had fixed nor accepted by its id, with a reason.
- Never commit a file nobody placed, or one that looks like a secret. Never fix a finding here.
- Never force-push, rebase a pushed branch or rewrite the base's history.
- Never merge while the stop is on and the person has not said an explicit yes.
- Never call `gh`, `glab` or git directly in this command's steps: the scripts do it.

---
name: merge-work
description: Land an issue's reviewed pull request on its base - a script checks it is ready (an approving review-work verdict for the head commit or a person's approval, passing checks, no conflict, the branch up to date with its base, every task in tasks/todo.md ticked), brings a branch that is behind up to date and waits for its checks, shows the person what will land and the command that rolls it back, waits for their yes (human.merge-work, on by default), merges in the project's style (squash by default) through the shared tracker client, recovers from a host error by reading the pull request's state again, records the real merge commit id, then switches to the base, pulls it, deletes the branch here and on the remote and closes the issue if the host did not. When the review asked for changes, the person may accept its findings by name, with a reason, and the merge goes on with them kept as owed. Never force-pushes; never merges with failing checks, a conflict or a must-fix finding no one accepted. Step 6 of doneness, merged. Use when someone types /merge-work, says "merge it" or "land it", or review-work approved the change.
user-invocable: true
model: sonnet
argument-hint: "[--depth light|standard|deep] [#issue] [pull request number]"
---
# /merge-work

A reviewed change lands on its base here. Every check and every git or tracker call is a script, so the same pull
request gets the same answer each time; the one judgment is the person's yes. No step reads a practice page, so no
gatherer starts (S15). What the command must do and never do is in `reference/ice.md`.

`<C>` is this command's folder (`.claude/skills/merge-work/`), `<S>` is `.claude/skills/_shared/`, `<I>` the issue's
folder, `.garura/project/issues/<n>/`, and `<W>` is `<I>/context/merge-work/`. After every step, record it:
`python3 <C>/scripts/merge_run.py status --issue-dir <I> --step <step> [--set key=value ...]` (S8).

## Step 1: Start (S8, S9)

1. The issue: the `#n` typed, else the number in the branch name (`feature/<n>-...`,
   `fix/<n>-...`), else `_unfiled`. The pull request: the number typed, else the branch's own.
2. Run `python3 <S>/run_check.py start --command merge-work --issue-dir <I> [--depth <the level typed>]` (S12; the
   depth changes no step here, and the run record names it), then read `<I>/status/merge-work.json`. When it says
   `merged`, say the merge already happened and go to Step 5 to finish the tidy-up (S9).
3. Settings from `.garura/core/config.yaml`: `human.merge-work` (`on` when absent) and
   `merge-work.style` (`squash` when absent; `merge` or `rebase` when the project says so).
4. Stop and name the files when the tree has uncommitted changes outside `<I>`.

## Step 2: Is it ready? (S1, S2, S14)

`python3 <C>/scripts/ready_check.py check --pr <pr> --issue-dir <I> --out <W>/ready.json`
(a verdict stays good when only its run records or merges of the base came after it, S11)

- Exit 0: ready. Go on.
- `needs_acceptance: true`: all that stands in the way is the review's must-fix findings (`must_fix`), and the person may
  accept them. Go on to Step 3, whose page lists them (S14).
- `already_merged: true`: go to Step 5 (S9).
- `behind: true` and no blocker, or only the review's must-fix findings: the base moved on. Bring the branch up to
  date (S2):
  `python3 <C>/scripts/ready_check.py update --pr <pr>` merges the base into the branch and pushes
  it, never with force. A conflict stops the run: say which base and that the person resolves
  it. Then `python3 <C>/scripts/ready_check.py wait --pr <pr>` until the checks finish, and run
  `check` again. Only merges of the base and run records after the verdict's commit keep the verdict current.
- Any blocker (S1): stop. Merge nothing. Tell the person each blocker in plain words, worst first, with what to do
  next: no approval or an out-of-date one, run `/review-work`; must-fix findings while `human.merge-work` is `off`,
  the two ways on of Step 3, by `/fix-work` or `/review-work --accept`; failing checks, `/fix-work`; an open task or
  checkpoint in `tasks/todo.md` (read by the shared reader `_shared/tasks.py`; a note line is not a task),
  `/build-work`; a conflict, merge the base and resolve it; a branch not pushed, push it.
- Exit 2: stop; the check could not run. Never read it as ready.

## Step 3: Show what lands, and wait for the person (S3)

`python3 <C>/scripts/merge_run.py plan --pr <pr> --style <style> > <W>/plan.json` gives the commits, the files,
the merge style and the rollback; show any line in `notes` with them.

Read `human.merge-work`:

- **`on`** (the default): write the page by `_shared/asking-a-person.md` ("The page at a stop") to
  `<W>/stop-draft.md`: that this change lands on the base and what it delivers, in the product's words; the pull
  request and its title, the commits and files in brief, the style, the checks and the verdict; and the rollback plan:
  when to use it (the base breaks after this lands) and the command, `git revert <merge commit>` (`git revert -m 1
  ...` for a merge commit), opened as its own pull request; and each finding already accepted (`owed`). Run `python3
  <S>/stop_page.py --command merge-work --issue-dir <I> --draft <W>/stop-draft.md` and show `<W>/stop.md` exactly as
  it is (S13). Wait for their explicit yes. "Sounds good" or "whatever you think" is not a yes; ask again.
- **`off`**: the stop is skipped, with no page; go on.

Record it: `python3 <S>/run_check.py stop --command merge-work --issue-dir <I> --answer "<their words, as typed>"`, or
`--skipped` with the setting off.

**When the review asked for changes (S14)**, the same page says so in its first part and lists, for each finding in
`must_fix`, its id, what is wrong and what could happen if it lands as it is. Then it gives the two ways on:

- fix them: `/fix-work --finding <ids>`, then `/review-work`;
- accept them and merge now. Say exactly what to type: "accept F1, F2 because <why>", with "until <YYYY-MM-DD>" at the end
  when `needs_end_date` is true for one. They stay owed, in `/view-work` and at the UAT sign-off.

"Approved" or "yes" alone accepts nothing: say again what to type. Never fill in an id or a reason for them. Record their
answer as above, then:

1. `python3 <S>/accept_findings.py --pr <pr> --issue <n> --issue-dir <I> --from-stop <W>/run.json --out <W>/accept.json`
   records it on the pull request and in `<I>/runs/accepted.md`. Exit 1: tell the person its `plain` line and ask again.
2. `python3 <C>/scripts/ready_check.py wait --pr <pr>`, then `check --pr <pr> --issue-dir <I> --out <W>/ready-after.json`.
   Merge only on exit 0. Findings in `left`: the person fixes or accepts those too, or the run stops here.

## Step 4: Merge (S4, S5, S6, S7)

Time passed since the first check? Check once more, into `<W>/ready-after.json` and never over `<W>/ready.json`, which is
what the person said yes to. Not ready any more: go back to step 1.

`python3 <C>/scripts/merge_run.py merge --pr <pr> --issue <n> --style <style> > <W>/merge.json`

It merges through the shared tracker client in the project's style, only while the head is the commit that was checked
(S4). After an error from the host it reads the pull request's state again: merged means the run goes on and says it
recovered; still open means it stops with the host's words, and nothing is deleted (S5). It records the merge commit
id the host gives, read again until it is there, never an empty one (S5). Then it switches to the base and pulls it
(in the other worktree when the base is checked out there), deletes the branch here and on the remote, and closes the
issue when `Closes #n` did not (S6). No push in it carries a force flag (S7).

With no git remote the same command merges here with git, pulls and pushes nothing, and
deletes only the local branch (S10). Tell the person each line of `notes`: the remote steps that
were skipped, or a style a local merge cannot use (`rebase` lands as a merge commit).

- `ok: true`: set the status to `merged` with `merge_id` and go on.
- `merged: false`: stop and show the host's words. The person decides whether to run again.
- `merged: true` with `problems`: go on, and name each problem in the reply (a branch that
  survived, an issue still open, a merge id the host never gave).

## Step 5: The tidy-up after a re-run (S9)

When the pull request was already merged, run Step 4's command anyway: it does no second merge,
and it finishes what is left (base pulled, branch deleted, issue closed).

## Step 6: Record the run (S8)

Write `<I>/runs/merge-work-<YYYYMMDD-HHMM>.md` in plain words: what it read (the pull request, the verdict and its
commit, the checks, the task list), whether the branch was updated, the person's yes or the skipped stop, what they
accepted and why, the style, the merge commit id, whether it recovered from a host error, what was deleted and closed,
the rollback command with the real id, and what is left open. Close the run: `python3 <S>/run_check.py check --command
merge-work --issue-dir <I> --record <file>` (S12). It sets the status to `done` only when every step left its output,
in order, and the person's stop was answered or skipped by its setting. Not `ok`: do the step it names and run it
again; what cannot be put right leaves the run **incomplete**, and the reply says what is missing. Never write `done`
by hand. Then commit the record on the base and push it, never with force:
`python3 <C>/scripts/merge_run.py record --issue-dir <I> --record <file> --issue <n>`.
A refused push, or no remote, leaves the record committed here; say so. The status file is never committed.

Reply in plain words first: what landed and where, that the branch is gone and the issue is
closed, what is still owed, and the one command that rolls it back. The pull request, the merge id and paths go after.

## Boundaries

- Never merge with failing or running checks, a conflict, an open task, no verdict on the head, or a
  must-fix finding the person has neither had fixed nor accepted by its id, with a reason.
- Never force-push, rebase a pushed branch or rewrite the base's history.
- Never merge while the stop is on and the person has not said an explicit yes.
- Never call `gh`, `glab` or git directly in this command's steps: the scripts do it.

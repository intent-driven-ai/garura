---
name: view-work
description: Show where an issue's work stands and which command comes next, at any time, on any branch, without changing anything. /view-work shows the current issue (the #n typed, else the branch's issue, else the plan's) - its tasks done and open from its task list, the checkpoints, the last run of each command from the run records and status files, the open questions, the pull request's state and what is still owed. /view-work all lists every open issue with a branch or a plan - number, title, open tasks, last command run and next command. The next command comes from a fixed table (no plan, shape-work; open tasks, build-work; all ticked and not landed yet, merge-work, which reviews the change when it has no verdict and lands it; changes requested, fix-work; the findings fixed, or every finding accepted, merge-work; merged with no QA verdict, validate-work; merged and validated, learn-work). A script prints the view; no model builds it. Writes nothing. Use when someone types /view-work, asks "where are we", "what is left" or "what do I run next".
user-invocable: true
model: sonnet
argument-hint: "[#issue | all | <product>]"
---

# /view-work

A person away for two days wants to know where the work stands and what to type next. This
command answers from the files and the tracker, and changes nothing. What it must do and never
do is in `reference/ice.md`. `<C>` is this command's folder (`.claude/skills/view-work/`).
`<specs>`, `<evidence>` and `<checkpoint>` are the issue's places, which `python3 .claude/skills/_shared/places.py --issue <n>` prints.

## Step 1: Pick the view (S2, S3, S10)

- `/view-work all`: the all view.
- `/view-work <product>`, a word that is not `all` or a number: the all view of that product's issues only (S10).
- `/view-work #12`, or a key such as `/view-work PAY-123`: the current view of that issue.
- `/view-work` alone: the current view of the branch's issue (`feature/<n>-...`; the issue this session works on, when the code is in a repository of its own), else of the
  plan in the branch's `<specs>/plan.md`.

## Step 2: Print it, by script (S1, S5, S6, S7)

Run one of these from the project's root, and show what it prints as it is:

```
python3 <C>/scripts/view.py current [--issue <n>]
python3 <C>/scripts/view.py all [--product <product>]
```

The script reads the issue's `<specs>/todo.md` (the checklist, which says what is done) and `<specs>/plan.md` (the task and checkpoint
blocks) through the shared reader `_shared/tasks.py`, from the working tree or from the issue's branch when the plan
is not here; a place where the two disagree prints as a note. It reads the run records in `<evidence>` and the status
files in `<checkpoint>` of the issue, its `context/grounding-questions.md` and the plan's Open questions,
the branches, and, through the shared tracker client's read verbs only, the list of open issues (the all view), the
issue, its pull request (the branch's, else the newest one the tracker finds for the issue, merged ones included, so a
branch deleted after merging still shows its pull request) and the QA verdict on the pull request or the issue (S5). The
current view shows each task and checkpoint with its tick, the last run of each command (and a step left mid-way in its
status file), the open questions, the pull request and its review, and the QA verdict (S5). It also lists each review
finding a person accepted instead of fixing: what is owed, who accepted it, why, and until when (S8), and, once the work
is merged, where the rollback plan is (S9). When work has begun and no note is kept for it, one line says so (S11). With the code in repositories of its own it says for
each one the issue needs its branch, its request and whether it landed (S12). The all view is one table: number, title, open tasks, last command run and
next command, for every open issue with a branch or a plan; closed issues are left out (S3).

The next command comes from the script's fixed table, read top to bottom; the first row that holds wins (S2). After a
review that asked for changes it names the findings still to fix, for `/fix-work --finding`; once a commit of `fix-work`
names each of them, it is `/merge-work` again. A change that has no verdict yet goes to `/merge-work`, which reviews it
and lands it; `/review-work` is for a person who wants the review alone. Never pick another command, add a reason of
your own, or reword the table's answer. When the person asks why, quote the row the script names (`--json` gives it as
`row`).

A note line that says the tracker could not be reached is shown as it is; the rest of the view
still comes from the files (S7). Never fill in a title, a review or a verdict the script could
not read.

## Step 3: Nothing to show (S4)

When the script prints one sentence (no current issue, or no open issue with a branch or a plan),
show that sentence and nothing more. It already names the command that starts the work.

## Step 4: Reply (S6)

Show the script's output word for word, then one line in plain words: the next command to type
and why, as the table gave it. The view is the script's output, not your summary of it: the same
files must print the same view every time (S6).

## Boundaries (S1)

- Never write a file, a status, a run record, a commit, a branch or a tracker comment, also not
  to "fix" something the view shows. Point to the command that does it instead.
- Never run a command the view recommends; the person types it.
- Never read the hidden eval under `<evidence>/eval/`.

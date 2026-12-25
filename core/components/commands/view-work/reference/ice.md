# view-work: intent, context, expectation

## Intent

Goal: let anyone on the team see, at any moment, where an issue's work stands and which command
comes next, without changing anything.

Limits:
- It writes nothing: no file, no commit, no branch, no comment, no status, no run record.
- A script prints the view from the files and the tracker. No model builds or words it, so the
  same files and the same tracker answers always print the same view.
- The next command comes from one fixed table, read top to bottom: no plan, then shape-work;
  open tasks, then build-work; every task ticked and nothing landed, or no verdict for the latest commit, then merge-work, which reviews and lands (review-work reviews and stops there); changes
  requested, then fix-work with the findings still open (or build-work when the review names a task never
  built), or accept them; every one of them fixed, then merge-work again; every must-fix finding accepted, or approved, then merge-work; merged with no QA verdict, then validate-work; a QA verdict that ran no lens, then learn-work; merged and validated, then
  learn-work.
- With nothing to show, it says so in one plain sentence and points to the command that starts
  the work.

Fails if:
- a file, a branch, a commit or anything on the tracker changed during the run;
- the next command shown is not the one the table gives for the facts shown;
- the all view leaves out an open issue that has a branch or a plan, or lists a closed one;
- a model wrote any part of the view, or the view guessed a fact it could not read;
- an empty view prints a blank screen or an error instead of a plain sentence.

## Context

- Who runs it: anyone on the team, at any time, on any branch.
- What it reads: `<specs>/plan.md` and `<specs>/todo.md` (on the working tree or the issue's branch),
  the issue's run records in `<evidence>` and status files in `<checkpoint>`, the issue's
  `context/grounding-questions.md`, the branches, and the issue and pull request through the
  shared tracker client (read verbs only).
- What it writes: nothing.
- Who checks it: its tests, with a scratch repository and a fake tracker.

## Expectation

- Scenario: S1 — the run writes nothing: no file, no git change and no tracker write
- Scenario: S2 — the next command comes from the fixed table, top row first
- Scenario: S3 — all mode lists every open issue with an open branch or plan: number, title, open tasks, last command run, next command
- Scenario: S4 — a run with nothing to show says so plainly
- Scenario: S5 — the current view shows, when the code is in repositories of its own, the branch and the request in each and whether it landed; tasks done and open, the checkpoints, the last run of each command (or that evidence is off, so no run record is kept), what the person approved, the open questions and the pull request's state
- Scenario: S6 — a script prints the view; the same inputs print the same text
- Scenario: S7 — a tracker that cannot be reached is named, and the rest of the view still prints from the files
- Scenario: S8 — each review finding a person accepted is listed as owed, with who, why and until when, and once every must-fix finding is accepted the next command is merge-work; a quality guard that is or was off is listed as not checked, and owed
- Scenario: S9 — once the work is merged, the view says where its rollback plan is
- Scenario: S10 — a product named (`/view-work argus`) lists only the open issues kept for that product, and the view of one issue names the product it is on
- Scenario: S11 — once work on an issue has begun and nothing was kept for it, neither here nor on its branch, the current view says so in one line
- Scenario: S12 — with the code in repositories of its own, the view says for each one the issue needs its branch, its request, its open tasks and whether it landed, and the next command names the repository when there are several

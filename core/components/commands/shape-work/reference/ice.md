# shape-work: intent, context, expectation

## Intent

Goal: turn the product model and the technical design into one issue, one branch and a plan of small, ordered
tasks that a builder can take one at a time, with a hidden eval kept apart. Step 4 of doneness: stories ready.

Limits:
- One issue for the work: found when it exists, created with a short body when it does not.
  The detail lives in `tasks/plan.md` and `tasks/todo.md` on the issue's branch.
- It reads `product/`, `design/` and `CONSTRAINTS.md` and never changes them. It writes no code.
- Every task is small enough for one focused session, delivers one vertical path, and says how
  it is checked. The riskiest work comes first.
- It never overwrites a plan that still has open tasks for other work.
- The hidden eval is written from the feature pages only and is never given to a builder or to the reviewer.
- It asks the person once. The only earlier stops block the plan: an open plan for other work, and two issues that match.

Fails if:
- a live acceptance criterion or "Must never" line of a planned feature is covered by no task;
- a task is XL, has "and" in its title or has no check, or the tasks depend on each other in a cycle;
- a tasks/ file holds or points to the hidden eval;
- a file under `product/` or `design/`, or `CONSTRAINTS.md`, is different after the run;
- a plan with open tasks for other work was overwritten;
- the run created a second issue for work that already had one, or committed a file that is not its own.

## Context

- Who runs it: a tech lead or a developer, after `design-tech`, before `build-work`.
- What it reads: `product/` (the index, every live feature page with its acceptance criteria and
  "Must never" lines), `design/DESIGN.md`, `design/ux/` when it exists, `CONSTRAINTS.md` with its
  "To set up" section, the repository, the tracker's open issues, and the practice pages gathered for the run.
- What it writes: the issue (found or created, then marked with a link to the plan), the branch
  `feature/<n>-<slug>`, `tasks/plan.md`, `tasks/todo.md`, the hidden eval in
  `.garura/project/issues/<n>/eval/`, and the run's status and run record.
- Who reviews it: the fresh-eyes reviewer, which sees `product/`, `design/`, `tasks/` and the
  questions, never the eval and never the author's reasoning.

## Expectation

- Scenario: S1 — finds or creates exactly one issue: a typed #n is read, else an open issue whose title matches is used, else one is created with a short body that points to tasks/plan.md
- Scenario: S2 — the branch feature/<n>-<slug> is cut from the default branch, unless the run is already on the issue's branch
- Scenario: S3 — never overwrites a tasks/plan.md or tasks/todo.md that still has open tasks for other work: it stops and asks
- Scenario: S4 — every live acceptance criterion and Must-never line of the planned features is covered by a task, and no task covers what no feature asks for
- Scenario: S5 — no XL task, no "and" in a title, no task with more than three criteria or covering more than three of different features, and every task has a check
- Scenario: S6 — riskiest first, a checkpoint after every three tasks, no dependency cycle, and the first task installs what CONSTRAINTS.md lists under To set up
- Scenario: S7 — tasks/plan.md starts with "Source spec: product/" and "Issue: #n"
- Scenario: S8 — the hidden eval has one scenario per criterion and Must-never line, only per Must-never line where checks.hidden-tests is must-never, or an Untestable line with its reason, uses only step-library sentences, and lives outside tasks/; with checks.hidden-tests off, as at light, none is written, no page about them is gathered, risky features included, and the reply says so
- Scenario: S9 — the fresh-eyes reviewer gets product/, design/, tasks/ and the questions, never the eval or the author's reasoning
- Scenario: S10 — asks once, at one stop that follows human.shape-work; on yes it commits tasks/ on the branch and marks the issue body with a link to the plan
- Scenario: S11 — nothing under product/ or design/, and not CONSTRAINTS.md, is changed by the run
- Scenario: S12 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in runs/approvals.md at each
- Scenario: S13 — the plan is cut lean: about one task per feature, S and M tasks, XS tasks that share files joined; the check warns when there are more than twice as many tasks as features, and when two XS tasks share files ("join them")
- Scenario: S14 — in a project with no tracker and no git remote the issue is a local file, and the pull is skipped and named in one line
- Scenario: S15 — a task that only tests what earlier tasks built (its files are only tests and every id it covers is covered by an earlier task) is an error: that check belongs to the checkpoint after them
- Scenario: S16 — when the run cuts or is on the issue's branch and specify-product, design-ux or design-tech left uncommitted changes in product/, design/, CONSTRAINTS.md or docs/adr/, it commits them as one commit "docs: the product model and the design for #n" before its own, unless one looks like it holds a secret, which it names and does not print, so build-work starts from a clean tree; any other uncommitted file stops the run and is named
- Scenario: S17 — at summary and full, a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S18 — one script decides the settings, never prose: the hidden eval is off at light and covers every line at standard and deep, for the whole run, so a risky feature does not turn it on; the fresh-eyes review runs once at standard, twice at deep and not at light, unless checks.fresh-review says otherwise; a value the person set wins, for risky features too
- Scenario: S19 — a task block is about 110 words, the set-up task left out: the check warns over that and fails over 1.25 times it
- Scenario: S20 — the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is, with every open question, the assumptions that matter most and links to the full files
- Scenario: S21 — the practice pages the run must have are copied into its own folder when it starts, the context-gatherer adds the ones this work needs, every skill and agent reads only those copies, and a must page that no tier of the context holds stops the run and is named

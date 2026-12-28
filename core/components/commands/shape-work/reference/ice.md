# shape-work: intent, context, expectation

## Intent

Goal: turn the product model and the technical design into one issue, one branch and a plan of small, ordered
tasks that a builder can take one at a time, with a hidden eval kept apart. Step 4 of doneness: stories ready.

Limits:
- The command holds the workflow: the steps, the stops and the checks. The delivery lead plans; the eval engineer
  writes the hidden eval; scripts find the issue, cut the branch and commit.
- One issue for the work, found or created with a short body. The detail lives in `<specs>/plan.md` and `<specs>/todo.md`.
- It reads `<product>`, `<ux>` and `<arch>` and never changes them. It writes no code.
- Every task is an execution unit: size M or smaller (at most five files), about two hours of agent work or less, no "and" in its title, at most three acceptance criteria, one part only; it delivers one vertical path and says how it is checked.
- It never overwrites a plan that still has open tasks for other work.
- The hidden eval is written from the feature pages and the design only. The planner, a reviewer and a builder never see it,
  and its writer never sees the plan.
- It asks the person once. The only earlier stops block the plan: an open plan for other work, and two issues that match.

Fails if:
- a live acceptance criterion or "Must never" line of a planned feature is covered by no task;
- a task is not an execution unit or has no check, or the tasks depend on each other in a cycle;
- a file under `<specs>` holds or points to the hidden eval, or the delivery lead was given or opened it;
- a file under `<product>`, `<ux>` or `<arch>` is different after the run;
- a plan with open tasks for other work was overwritten;
- the run created a second issue for work that already had one, or committed a file that is not its own.

## Context

- Who runs it: a tech lead or a developer, after `design-tech`, before `build-work`.
- What it reads: nothing of the work itself. The delivery lead reads `<product>`, `<arch>`, `<ux>`, the repository and what the
  context holds for its role; the eval engineer the feature pages and the design; the reviewer `<product>`, `<arch>` and `<specs>`.
- What it writes: the issue (found or created, then marked with a link to the plan), the branch `feature/<n>-<slug>`,
  `<specs>/plan.md`, `<specs>/todo.md`, the hidden eval in `<evidence>/eval/`, and the run's status and run record.

## Expectation

- Scenario: S1 — finds or creates exactly one issue: a typed #n is read, else an open issue whose title matches is used, else one is created with a short body that points to <specs>/plan.md; where the tracker shows a write first, nothing is written there before the person saw it and said yes
- Scenario: S2 — the branch feature/<n>-<slug> is cut from the default branch by a script, unless the run is already on the issue's branch
- Scenario: S3 — never overwrites a <specs>/plan.md or <specs>/todo.md that still has open tasks for other work: it stops and asks
- Scenario: S4 — every live acceptance criterion and Must-never line of the planned features is covered by a task, and no task covers what no feature asks for
- Scenario: S5 — no task of size L or XL, none touching more than five files, none whose size letter is smaller than its files (XS one, S two, M five), none without an estimate or estimated over two hours, no "and" in a title, no task covering more than three acceptance criteria, and every task has a check; a letter larger than its files passes
- Scenario: S6 — riskiest first, a checkpoint after every three tasks, no dependency cycle, and the first task installs what <arch>/CONSTRAINTS.md lists under To set up
- Scenario: S7 — <specs>/plan.md starts with "Source spec: <product>/" and "Issue: #n"
- Scenario: S8 — the hidden eval has one scenario per criterion and Must-never line, only per Must-never line where checks.hidden-tests is must-never, or an Untestable line with its reason, uses only step-library sentences, and lives in <evidence>/eval/; it is written by the eval engineer, who never sees <specs>; with checks.hidden-tests off, as at light, no eval engineer starts, risky features included, and the reply says so
- Scenario: S9 — the fresh-eyes reviewer gets <product>, <arch>, <specs> and the questions, never the eval or the author's reasoning, and a new delivery lead fixes what it finds
- Scenario: S10 — asks once, at one stop that follows human.shape-work; on yes it commits <specs> on the branch and marks the issue body with a link to the plan; where the tracker shows a write first, nothing is written there before the person saw it and said yes
- Scenario: S11 — nothing under <product>, <ux> or <arch> is changed by the run
- Scenario: S12 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one short record and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in <evidence>/approvals.md at each
- Scenario: S13 — the plan is cut lean: about one task per feature, S and M tasks, XS tasks that share files joined; the check warns when there are more than twice as many tasks as features, and when two XS tasks share files ("join them")
- Scenario: S14 — in a project with no tracker and no git remote the issue is a local file, and the pull is skipped and named in one line
- Scenario: S15 — a task that only tests what earlier tasks built (its files are only tests and every id it covers is covered by an earlier task) is an error: that check belongs to the checkpoint after them
- Scenario: S16 — when the run is on the issue's branch and specify-product, design-ux or design-tech left uncommitted changes in <product>, <ux>, <arch> or <notes>, or uncommitted run records, questions or the person's corrections, it commits them as one commit "docs: the product model and the design for #n" before its own, unless one looks like it holds a secret, which it names and does not print; any other uncommitted file stops the run and is named
- Scenario: S17 — at summary and full, a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S18 — one script decides the settings, never prose: the hidden eval is off at light and covers every line at standard and deep, for the whole run, so a risky feature does not turn it on; the fresh-eyes review runs once at standard, twice at deep and not at light, unless checks.fresh-review says otherwise; a value the person set wins, for risky features too
- Scenario: S19 — a task is written in whole sentences somebody understands at first reading, and says nothing twice: it points to the feature page, the flow and the section of the design; no task is refused for its length
- Scenario: S20 — the person approves one page, whole, that stop_page.py checked, shown exactly as it is, with every open question, the eval engineer's among them, the assumptions that matter most and links to the full files
- Scenario: S21 — the delivery lead, the eval engineer and the reviewer each ask the context for what their role must know, no part of the command names a page of the context, and at summary and full the run proves who asked and what came back from which tier
- Scenario: S22 — a script says on which model and at which effort each agent starts; the plan's check and the eval's check each name every problem at once, and all of them go to one new agent of that role; the plan's check gets up to three such rounds and the eval's check one, and when the check still fails after the last round the run stops and shows the person what fails
- Scenario: S23 — the plan rests on the model, the screens and the design of the product the work is on, which the issue keeps for every later command: the product named, else the one kept for the issue, else the only one; with several and none named, the run stops and names them
- Scenario: S24 — with the code in repositories of its own, each task and checkpoint of the plan names the one repository it works in when there are several, the person approves that split with the plan, and the run records which repositories the issue needs; the plan and the notes are committed in Garura's home, and the branch is cut in each repository when its work begins

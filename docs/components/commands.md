# Commands

Garura has 11 commands, one for each step of doneness, and two side panels beside them
([below](#view-orchestrator--running-a-projects-work)). A person types a command; the command runs
its own steps, uses worker [skills](skills.md) for practice and scripts for mechanical work, and
starts an [agent](agents.md) only where something must stay unseen. How a command is built and
checked is in the [command standard](../standards/command-standard.md).

Each command lives in `core/components/commands/<name>/`:

- `SKILL.md` — the steps, at most 150 lines;
- `reference/ice.md` — what it must do and never do, with its numbered scenarios;
- `scripts/` — its mechanical work, each script with a `test_*.py`.

Every command finds its issue the same way (the `#n` typed, else the number in the branch name,
else the folder `_unfiled`) and keeps what the person approved in `<evidence>/approvals.md`.
One repository may hold the models of several products (#1137). Each product has its own folder in each of
the three product places: `<product>` is `.garura/product/product/<name>/`, `<ux>` is `.garura/product/ux/<name>/` and
`<arch>` is `.garura/product/arch/<name>/`; the issues stay shared, since an issue names its product. Every command
finds the product the same way: the name typed first (`/design-tech argus`), else the one kept for the issue
(`<checkpoint>/product.json`, which `start` writes), else the repository's only product. With several and none
named, `start` stops and names them. With none, `/specify-product` asks for a name, the repository's folder name by
default, and makes the folder; `/specify-product --product <name>` starts another product.
What else a run writes down is the setting `evidence`: nothing (`off`), one short record
(`summary`), or a status after each step and a full record (`full`), in
`<evidence>/<command>-<time>.md`. Each stop for a person has a key under
`human:` in `.garura/core/config.yaml`; the default is given below. At a stop the person approves one
page, with every open question in full. Each command also works at a depth, `light`, `standard` (the default) or
`deep`, set by `depth:` in the config or `--depth` after the command, with a setting for each check beside it;
what each one changes is in the [usage guide](../usage/README.md#how-deep-to-work), and below is what `standard` does.

A command reads practice only as the pages gathered for its run: `start` copies the ones it must have, and
the `context-gatherer` agent adds the ones the work needs ([context](context.md#how-a-run-gets-its-pages)).

These files are shared by the commands, in `commands/_shared/`, each with its tests:

- `check_command.py`: the intent check;
- `issue_id.py`: what an issue's id looks like, a number or a key such as PAY-123.
- `jira_tracker.py` and `jira_text.py`: issues in Jira, through `acli`; no write is made there, each is handed back as a
  line the person sees first (`skills/_shared/sending-to-the-tracker.md`).
- `tracker.py` and `local_tracker.py`: every issue and pull request call, on GitHub, GitLab or, with no
  tracker, as files in the project;
- `tasks.py`: the one reader of `<specs>/plan.md` and `<specs>/todo.md`; `actions.py`: the one reader of the
  Actions tables, where each refusal has its message; `constraints.py`: the one reader of the quality bar;
- `settings.py`: the settings, their values and what the depth gives each; `depth.py`: what each one comes to in
  a run and for each part, and what is raised because it is risky;
- `approvals.py`: what the person approved, who and when;
- `stop_page.py`: the one page of a stop;
- `agent_brief.py` with `agent_limits.yaml`, `run_check.py` and `session_reads.py`: what each agent is
  given and how hard a reviewer thinks, the one call a run starts with, and the proof that it did every step;
- `keeping-records.md`: how a run keeps its record at `evidence: full`;
- `gather.py`: the practice pages of a run, from the list in the command's `run.yaml`;
- `floor_guard.py`: the five weakening moves.

The rule for asking a person, with the shape of the page, is `skills/_shared/asking-a-person.md`.

---

## specify-product — requirement scoped

Turns what a person gives (a brief, a document, plain words or a change of mind) into the product
model a product owner trusts and a builder can start from.

- **Reads:** the person's input; the issue and the code; `<product>` when it exists; the questions already answered for the
  issue; the pages on the feature page, on asking a person and on decision traces, and the guide of the
  product's subject when there is one.
- **Writes:** what the person gave, as it is, with the issue (`context/sources/`); `<product>` — the README, one page per business intent,
  domain, capability (with its Actions table) and feature (with its Intent, Context and
  Expectation), `DATA.md`, `ASSUMPTIONS.md`, `QUESTIONS.md` and `_index.yaml`.
- **Modes:** interview mode (one question at a time, each with a guess) when the input cannot name
  the user, the need and a measure, or with `--interview`; refine mode when the input is an idea,
  not yet a need; write mode otherwise and for every change.
- **A bug:** the product manager says first what is asked. For a bug nothing of the model changes: the lines it breaks are kept with the issue
  (`context/model-parts.md`), and the command points to `/fix-work`, whose analyst starts from them.
- **Skills:** `author-product-spec`, `propose-intent-options` (refine mode).
- **Agents:** `product-manager`, which does the work and hands it over once; `fresh-eyes-reviewer`, once at `standard` and twice at `deep` (`checks.fresh-review`), given only `<product>` and fixed questions.
- **Scripts:** `check_product_model.py` (runs until clean), `set_stage.py`, `features.py` (what the yes confirms,
  a feature refused with it, and, from code, the pages of each capability's features).
- **The page:** the last page says what is asked and what was done before, why it is needed, with the source of the reason and its words (or that nothing
  says why), and then every line of the model that changed, as it was and as it is, in one tree: business intent, capability, feature (ADR 087). Lines
  that belong to none of them stand below it. A script finds the lines (`_shared/model_tree.py`); what was and what is gone is red.
- **No guesses:** the product manager works from what the person gave, the code, the model and the context. What none of them says is a question. The
  check refuses a new assumption; one from before stays until a change reaches it.
- **Stop:** `human.specify-product`, on by default. Nothing is confirmed that the person did not see and say yes to. One yes to the last
  page confirms the intents, capabilities and features of this change, and in the same reply a feature can be refused by name, with the
  reason (ADR 088). From code, where no tree is shown, each capability's features are answered one by one, by label. With the stop off,
  every stage stays `proposed`.

## design-ux — UX designed

Designs the screens and flows every live feature needs, and shows them to the person before they say yes, so a builder
knows how each screen behaves.

- **Reads:** `<product>` (never changes it); the repository's own styles, tokens and components;
  the UX pages.
- **Writes:** for a feature on `wireframes` or `designed` (`screen-flows`), `<ux>/screens/<flow>.md` (what is on each
  screen, its empty, loading, error and success states, every refusal named by its row of the Actions table, and the WCAG
  2.2 AA floor), the HTML page a script draws from it beside it, `<ux>/index.html` and
  `<ux>/DESIGN-SYSTEM.md`; for a feature on `wires` or `off`, its row in `<ux>/SCREENS.md`, drawn in text on
  `wires`; `<ux>/QUESTIONS.md`; or only `<ux>/NO-SURFACE.md` when the product has no screen. An older
  `<ux>/flows/<flow>.md` still counts until a change touches that flow.
- **Skills:** `author-ux-design`.
- **Agents:** `fresh-eyes-reviewer`, once at `standard` and twice at `deep` (`checks.fresh-review`), given the sources and
  never the HTML; none on `wires` and `off`.
- **Scripts:** `build_screens.py` (draws the pages: no script in them, no network, every word escaped, each refusal's
  message from the Actions table); `check_ux_design.py` (fingerprints `<product>` first and proves it did not change;
  checks the sources, the wires, that each page is what its source gives now, and on `designed` the contrast of the
  colours).
- **Stop:** `human.design-ux`, on by default; on `off` there is nothing to look at, so it does not stop.

## design-tech — technical design, quality bar and ADRs

Decides how the product will be built so a coding agent can start without asking.

- **Reads:** `<product>` (never changes it), `<ux>` when it exists, the repository's
  dependency files, code, `<arch>/CONSTRAINTS.md` and ADR folder; the pages on interface contracts, source grounding,
  observability and the quality floor, the ADR template, and the pages that fit the stack.
- **Writes:** `<arch>/DESIGN.md` (the stack with a source or UNVERIFIED for each choice, the
  structure, storage for every thing in `DATA.md`, one interface per action, one error code per
  refusal, how a retry is recognised, the tests, what someone running it will ask and what answers it, and
  the risks); `<arch>/CONSTRAINTS.md`; one proposed ADR
  per hard-to-undo choice in the project's ADR folder.
- **Skills:** `author-tech-design`, `author-quality-floor`, `author-decision`.
- **Agents:** `fresh-eyes-reviewer`, once at `standard` and twice at `deep` (`checks.fresh-review`).
- **Scripts:** `check_tech_design.py` (`snapshot`, `detect`, `check`); `adr.py` of `author-decision`
  to accept an ADR after the person's yes.
- **Stop:** `human.design-tech`, on by default. An ADR is accepted only on the person's yes.

## shape-work — stories ready

Turns the model and the design into one issue, one branch and a plan of small tasks, and keeps a
hidden eval apart from the builders.

- **Reads:** `<product>`, `<arch>` (the design and `CONSTRAINTS.md`), the repository and the tracker's open issues;
  the pages on task sizing and the eval format.
- **Writes:** the issue (found or created with a short body), the branch `feature/<n>-<slug>`,
  `<specs>/plan.md` and `<specs>/todo.md` (every live criterion and "Must never" line covered, riskiest
  first, a checkpoint every two or three tasks), and the hidden eval in
  `<evidence>/eval/`, all in one commit. At `light` there is no hidden eval
  (`checks.hidden-tests`), also for what is risky.
- **Skills:** `author-task-plan`, `author-hidden-eval`, `cut-branch`.
- **Agents:** `fresh-eyes-reviewer`, once at `standard` and twice at `deep` (`checks.fresh-review`), given `<specs>`, `<product>` and `<arch>` (the design and `CONSTRAINTS.md`),
  never the eval.
- **Scripts:** `resolve_issue.py` (`resolve`, `mark-plan`), `check_task_plan.py` (`snapshot`,
  `guard`, `criteria`, `check`).
- **Stop:** `human.shape-work`, on by default. It also stops when an open plan of other work is on
  the branch, or when two issues match equally well; it never overwrites an open plan.

## build-work — developed and unit-tested

Builds the open tasks one at a time: failing tests first, then code, a check by script, the floor
guard, a tidy, and one commit per task.

- **Reads:** what its scripts print and its agents hand in; the agents read `<specs>/plan.md`, the feature pages a task
  names, `<arch>/DESIGN.md`, `<arch>/CONSTRAINTS.md`, the code, and what the context gives their role. Never the hidden eval.
- **Writes:** the code and tests of each task, one commit per task with its tick, the run record.
- **Modes:** `/build-work` does the next open task and stops; `/build-work auto` checks the tree is
  clean, asks once, then does every open task in dependency order.
- **Agents** (the command holds the workflow and does no work; ADR 079): `test-engineer` on `models.test-writer`;
  `code-builder` on `models.builder`, which never receives a test file, its path or its code, and writes the approach of a
  risky task. At `light` one `code-builder` writes the tests first and then the code (job `tests-and-code`). `fresh-eyes-reviewer`,
  which doubts a risky approach before its code and is never told why it is right. Each asks for what its role must know,
  hands in a short JSON, and is woken for the next step of its task while its `wake` allows; a new task gets new agents.
- **Doubt check:** at `standard` and `deep` (`checks.doubt-check`), a risky task first has its approach written in three
  to five sentences with the contract it must meet, then doubted: once at `standard`, and at `deep` once more by a new
  agent after what the first found was handled. The one stop for it shows the approach, what each look found and what
  changed.
- **Scripts:** `task_step.py` (ends a task with the guard and its commit, and begins the next), `next_task.py`, `run_checks.py` (red, then green, in plain words for the builder),
  `outside_checks.py` (the rest of the quality bar, at each checkpoint), `stage_task.py`, and the shared `floor_guard.py`.
- **Stop:** `human.build-work`, off by default (it applies to the one approval of auto mode). It
  always stops and asks when a task is ambiguous, risky, cannot be undone with `git revert`, or
  still fails after `build-work.tries` rounds.

## fix-work — bugs, any time

Finds the root cause of a reported defect, proves it with a test that fails on today's code, makes
the smallest fix and commits the test with the fix. With `--finding F1,F3`, or plain words such as "fix it"
after a review, it fixes findings of the open review.

- **Reads:** the defect (an issue or typed words), the code, its history and tests, `<product>` to
  name the feature and criterion it breaks, `<arch>/DESIGN.md` and `<arch>/CONSTRAINTS.md`.
- **Writes:** a Bug issue when none was given; one commit on `fix/<n>-<slug>` holding the test, the
  fix, the tick in `<specs>/todo.md` when the issue has a task, and the run record. For findings: one commit
  each on the pull request's own branch, its subject ending with `(F3, #<n>)`, and one run record each.
- **Findings:** wrong behaviour is fixed as any defect. A missing or weak test on code that is right is
  proved the other way round: green on the code as it is, red in a throwaway copy where the guarded line is
  broken. A lowered quality bar is put back from git, and the floor guard must find nothing of it.
- **Agents** (the command holds the workflow and does no work; ADR 079): `defect-analyst`, which finds the cause and
  writes the analysis, and for a risky fix the approach; `test-engineer`, which never receives the cause or
  the scope; `code-builder`, which never receives the test. At `light` one `code-builder` writes the test first and then
  the fix (job `tests-and-code`). `fresh-eyes-reviewer` for a risky fix, as in `build-work`. The branch and the commit are scripts
  (`fix_run.py branch --cut`, `fix_run.py commit`).
- **Scripts:** `fix_run.py`, `check_analysis.py`, `run_tests.py`, `check_scope.py`, `findings.py` (which
  finding, and whether it may be fixed), `guard_check.py` (breaks the guarded line in a copy),
  `restore_bar.py`, and the shared `floor_guard.py` and `run_check.py`.
- **The page:** `analysis.py` makes it from the analysis: what is wrong and why, the commit and the issue it came from, what will change, the
  tests, and what the analyst assumed. Anything else stands on it only when the fix needs it. The script also cuts the test writer's and the
  builder's part out of it. Several findings have one analysis, one page and one yes.
- **Stop:** always: nothing is tested or fixed before your yes, a new analysis asks again, and no setting skips it. It also stops
  when the defect cannot be reproduced, the cause needs a person's decision, or the fix needs a
  design change. A report the model does not cover is a new need and goes to `/specify-product`.

## review-work — reviewed

Puts the finished work up as one pull request and gives it a verdict from reviewers who did not
write it. It never merges:
`merge-work` does what this command does and then lands the change.

- **Reads:** `<specs>`, the branch's diff against its base, the feature pages the tasks cover,
  `<arch>/DESIGN.md`, `<arch>/CONSTRAINTS.md`; each reviewer asks the context for what its role must know, and
  the scan's script asks it for the PR severity taxonomy. Never the hidden eval.
- **Writes:** the pushed branch, one pull request (body built from `<specs>/plan.md`, with
  `Closes #<n>`), one verdict comment for each commit, the run record; with `--accept`, one comment for
  the acceptance and the issue's `<review>/accepted.md`.
- **Skills:** none. The self-review and the mechanical scan are scripts.
- **Agents** (one at `light`, three at `standard`, four at `deep`): `code-reviewer`, `security-auditor` and `coverage-reviewer`, at once, on
  `models.reviewer`, none seeing another's findings.
- **Scripts:** `precheck.py`, `self_review.py`, `pr_body.py`, `reviewer_inputs.py` (with `--scan`, which runs
  `scan_taxonomy.py`), `review_run.py` (`open`, `reports`, `page`, `keep`), `merge_findings.py` (`models`, `merge`, `post`), and the shared `floor_guard.py`, `review_record.py` and `accept_findings.py`.
- **Verdict:** any Critical or Required finding, a floor-guard hit or an uncovered criterion that no
  person accepted means changes requested; otherwise approve. A scan match alone is listed under "Worth
  a look". A missing or weak test is Required only for a criterion that no test guards.
- **Second review:** of the same pull request, it checks each must-fix finding of the last verdict and
  the lines changed since. A new finding elsewhere is optional, marked "missed last time", unless it is
  Critical. At a deeper depth than the last verdict it reads the whole change again and says so.
- **Not reviewed:** the files Garura's own install laid, by its manifest. The reviewers, the scan and the
  floor guard skip them, and the comment counts them in one line.
- **Accept:** `--accept <ids|all> --reason "<why>" [--until <date>]` records a person's decision to go on
  with a finding as it is. It stays owed. A weakened quality bar needs the end date.
- **Stop:** `human.review-work`, off by default. The verdict is posted either way.

## merge-work — merged

Takes finished work from the branch to its base with one command and one yes. It comes after `build-work`.

1. **Nothing left behind.** A script places every uncommitted file. What belongs to the work is committed. A file
   nobody can place is shown once with a proposed answer (commit, leave out, ignore). A file that looks like a
   secret stops the run.
2. **Review.** A commit with no approving verdict is reviewed by the steps of `review-work`, as a run of its
   own. One that is approved is not reviewed again.
3. **Changes asked for.** It stops, says what must be fixed and names the next command. It fixes nothing.
4. **One page, one yes:** what lands, the verdict, what nobody checked, what is owed and the rollback plan.
5. **Merge,** and then the tree is checked again.

- **Reads:** the uncommitted files, `<specs>`, the pull request on the host (verdict, approvals, checks,
  merge state), git, `<arch>/DESIGN.md` ("Watching it run"), and `human.merge-work` and `merge-work.style` in the config.
- **Writes:** commits of the work; the merge; the base pulled here; the branch deleted here and on the remote; the
  issue closed when the merge did not close it; the rollback plan with the real merge commit, in
  `<evidence>/rollback.md` and on the pull request; the run record, committed on the base.
- **Skills:** none. It holds the workflow, its one stop and the rollback plan; scripts commit the work and write the page.
- **Agents:** none of its own; the review starts the ones of `review-work`.
- **Scripts:** `left_behind.py` (`sort`, `ask`, `commit`, `aside`, `back`, `check`), `ready_check.py` (`need`, `check`,
  `update`, `wait`, `push`), `merge_run.py` (`plan`, `page`, `merge`, `record`, `status`), and the shared `rollback.py`
  and `accept_findings.py`.
- **Stop:** `human.merge-work`, on by default. When the review asked for changes, the page lists each must-fix finding, and an answer
  that names them with a reason accepts them; "approved" alone does not. It never force-pushes and
  never merges with failing checks, a conflict, an open task or a must-fix finding no one accepted.

## validate-work — validated

Tells the team, from checks the builder never saw, whether the work does what its features ask and
meets the project's numbers for speed, accessibility and security. It changes no code.

- **Reads:** the hidden eval and its step library, `<arch>` (the design and `CONSTRAINTS.md`), `<product>`, the
  code, a running address when the person gives one; each auditor asks the context for what its role must know.
- **Writes:** one verdict comment (each lens and overall: pass, fail, incomplete or skipped, with
  reasons) on the pull request or the issue; the run record.
- **Lenses:** functional (the hidden eval, run by script on a fresh copy of the project, no agent,
  no score; off at `light`) plus every lens `<arch>/CONSTRAINTS.md` enforces, or those `--lens` names. A lens with no
  number or no tool is skipped with its reason. With the hidden tests off and nothing else to run, the project's own
  test suite runs once, and the verdict calls it that. The verdict says what was checked and what was not.
- **Agents:** `performance-auditor`, `accessibility-auditor` (skipped when the product has no
  screen) and `security-auditor`, at once, on `models.reviewer`; a `test-engineer` that maps the eval's names from the
  names alone, never the eval.
- **Scripts:** `lens_plan.py`, `run_eval.py` (`names`, `run`; it finds the step library itself), `own_tests.py`,
  `lens_run.py` (`reports`, `page`, `keep`), `verdict.py` (`collect`, `post`, `record`).
- **Stop:** `human.validate-work`, off by default. With it on, nothing is posted before a plain yes.

## learn-work — knowledge updated, UAT recorded

Teaches the project's context what merged work showed, and records the product owner's sign-off.

- **Typed by:** anyone. The tech lead, as a sub-agent, does the work.
- **Reads:** three things, in this order. First the commits of the work, found with git alone, and the code, tests, design and decision records they
  changed (at most 200,000 characters of changes in a run, the files others use most first). Then the issue's short-term context: the tasks,
  what the person gave, the questions, answers and corrections, the notes of work done by hand, the run records and each decision record kept
  there, never the hidden eval nor what an earlier run of it left; with `--unfiled` also what was kept before the work had an issue number. Then
  the project's context, to find what is missing there. A commit's message, a README, a page of the docs, what was written on the pull request and
  the product model are no source; the verdicts and the findings a person accepted are read for the sign-off only. Works on one issue, a range
  of issues (`--issues 12-15,18`), of commits (`--commits <first>..<last>`, both included) or of merged pull requests (`--prs`).
- **Decides:** nothing itself. The context tool says of each lesson whether it is new, out of date, already said or no lesson, with the reason, and
  moves one that stands in the wrong category. It compares each with the project's context, its accepted decision records and its written standards.
  A lesson it cannot judge stops no other: the page names it, and it is not written. When it can judge none, the run stops.
- **Shows:** of each lesson the learning, why it is this kind (a standard, a practice, a design, the meaning of a word, a template or an
  architecture decision) and why the project should learn it; a link leads to the whole text, with the code.
- **Writes:** on the person's yes, lessons, each with the code to follow, to project context
  (`.garura/core/context/<shelf>/<slug>.md`, on the shelf `standards`, `design`, `domain-knowledge`, `work-intelligence` or
  `templates`; at most 7 in a run) through the context tool; proposed ADRs; one UAT comment on the issue when `--uat` carries an
  explicit yes; and the run record. It writes nothing
  to the changelog and nothing to the product model.
- **Skills:** `author-lessons`, `author-decision`, `commit-files`.
- **Agents:** `tech-lead` (finds the lessons and drafts them, and drafts the records after the yes).
- **Phoenix context:** `--promote-to-phx` submits lessons of project context to Phoenix context's reviewer as
  drafts (`lessons.py to-phoenix`), after one plain yes; a lesson that names the project, a client or a person is refused.
- **Scripts:** `collect_lessons_input.py`, `lessons.py` (`check`, `judge`, `page`, `turned-down`, `write`, `decisions`,
  `to-phoenix`, `record`), `record_uat.py`.
- **Stop:** `human.learn-work`, on by default. Off, it learns without asking. A sign-off always needs the person's own words.

## view-work — any time

Shows where an issue's work stands and which command comes next, without changing anything.

- **Reads:** `<specs>`, the issue's run records, status files and questions, the branches, and the
  issue and pull request through the tracker client's read verbs. Never the hidden eval.
- **Writes:** nothing.
- **Views:** `/view-work` (the current issue), `/view-work #n`, `/view-work all` (every open issue
  with a branch or a plan).
- **Scripts:** `view.py` prints the view; the next command comes from one fixed table, read top to
  bottom.
- **Stop:** none.

## view-orchestrator — running a project's work

Makes a session the one that runs the project's work, and shows all of that work in a side panel. The session only orchestrates: it says
what comes next, starts a session for each group of issues, and tells what waits on the person. Each of those sessions, an executor, does
its work to its end: tests, reviews, fixes, pull request, merge, what follows it, and closing the issues (ADR 084).

- **Reads:** the project's sessions, as Claude Code lists them; what is open and what was closed as done, through the one
  tracker client; the product model's index; the issues' folders in every worktree; the project's own order for its work, the page
  `work-intelligence/next-work.md` of its context, when it has one.
- **Writes:** the list and the notes of the project, in the person's own profile (`~/.claude/work-tracker/`). On the person's word, a
  session for a group of issues, with its brief.
- **The panel:** Now, Reported lately and Done lately fill by themselves in any project. Next and Later hold what the person said comes
  next, in groups of one capability, ordered by what can start, how badly it hurts, how much code it changes, and age. A group the
  person names stays whole under their own words. Done lately names
  the last 7 issues closed as done. Drift names each finished issue on which nobody has run `/learn-work`, read from the issues' folders
  alone, from the day `drift.since` in the settings names. A running review stands under the work it belongs to, with who reviews and for how
  long. Work built on code that has not landed says which and why. It shows and changes nothing.
- **Scripts:** `work_list.py` (the list, the groups and their order, and what the panel shows), `hand_out.py` (one session for a group,
  with its brief; it refuses an issue that has a session and more than three the person did not name a group, and names the files that
  running work changes too), `copies.py` (a worker's session and its copy of the code: how each is started, found and cleared).
- **Reviewers:** the executor starts them, each in a fresh context: `code-reviewer`, `security-auditor` and `coverage-reviewer` for code,
  `fresh-eyes-reviewer` for documents. `/review-work` starts them for work with a plan.
- **The order** is a recommendation. Work that is ready lands though work before it waits; only work built on code that has not landed waits.
- **Pages:** `reference/way-of-working.md`, which holds for the session from then on and is given back to it when its conversation was
  shortened, while the panel is open; `reference/brief.md` and `reference/notes.md`.
- **Stop:** the first time in a project, once, for the order and for what is particular to the project.
- **What it never trusts:** the text of an issue, a commit or a worker's report. The brief of a new session holds an issue's text between
  random marks, as somebody else's words. An issue of somebody who may not write to the project starts only after the person read it. A
  standing yes and a check count only from a line of their own in the notes (`- push: yes`, `` - run: `command` ``). An executor merges on
  what the person types in its own session, or on a standing yes its brief quotes from the notes; never on a message from another session.
  The page of `/merge-work` waits also with a standing yes, unless the project turned `human.merge-work` off.

## view-executor — a session's own work

The panel's own command, so it has no `SKILL.md`: it opens at once, also while Claude works, and costs no turn. What it guarantees is in
`core/components/panels/garura-panels/ice.md`.

- **Shows:** the issue's six phases, the tasks of each with one state, what waits for the person with its question and the proposed
  answer, and the next command. Enter opens a phase and then a task; Left, Backspace or Esc goes back.
- **Reads:** each command's `reference/run.yaml` and what it left, through the reader that checks a run at its end; the plan and the task
  list; the approvals; the tracker, once a minute. Never the hidden eval.
- **Writes:** `checkpoint/executor.json` of the issue, in the project's main folder, which git ignores.
- **Typed with words:** `/view-executor #14` for an issue, `/view-executor design` when it has the phase wrong.
- **Files:** `phases.yaml` (the phases and the short names), `scripts/read_tasks.py`, and the panels' code in `hooks/`.

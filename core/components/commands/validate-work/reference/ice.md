# validate-work: intent, context, expectation

## Intent

Goal: tell the team, from checks the builder never saw, whether the built work does what its
feature pages ask and meets the numbers the project set for speed, accessibility and security.
This is step 9 of doneness: QA tested.

Limits:
- The functional lens is the hidden eval, run by a script with no agent and no score: it passes
  only when every scenario passes. A step the step library does not hold is a failure, never
  improvised. An untestable scenario is listed, never counted as a pass.
- Every other lens checks against what `<arch>/CONSTRAINTS.md` sets. A lens with no number or no tool
  says so and is skipped; no number is invented and no guess is reported as a measurement.
- Performance covers every kind of work: web pages, API responses, start-up and setup, batch jobs.
- The auditors work at once, each in a fresh context, read-only. None sees another's findings, the
  builder's reasoning or the eval.
- It changes no code, test, eval, `<product>`, `<ux>` or `<arch>` (with `<arch>/CONSTRAINTS.md`).

Fails if:
- the functional lens reads pass while a scenario failed, was untestable or did not run;
- a step outside the step library was run, or a name with no value was guessed;
- a performance number appears that no tool measured, or a skipped lens gives no reason;
- an auditor was given the eval, another auditor's findings or the builder's notes;
- a failing scenario is reported without its criterion id and the step that failed;
- the verdict was posted while the person's stop was on and they had not said yes;
- a file of the code, the eval, `<product>`, `<ux>` or `<arch>` changed in the run.

## Context

- Who runs it: QA, a tech lead or a developer, on the issue's branch after `build-work` or
  `review-work`, or on the merged work.
- What it reads: the hidden eval in `<evidence>/eval/` and the step library
  shape-work saved beside it; `<arch>/CONSTRAINTS.md`; `<arch>/DESIGN.md`; `<ux>`; `<product>`;
  the code; a running address when the person gives one; what the context gives each role.
- What it writes: the verdict comment on the pull request or the issue, the run's status and run record, and each finding the person dismissed as a false alarm, in `<review>/false-alarms.md`. Nothing else.
- Who checks it: the eval runner (a script), the test engineer who maps the eval's names from the
  names alone, and the performance, accessibility and security auditors, each in a fresh context.

## Expectation

- Scenario: S1 — the functional lens passes only when every scenario of the hidden eval passes, run by a script with no agent and no score
- Scenario: S2 — a step that is not a sentence of the step library, or a name with no value, fails its scenario and is never improvised
- Scenario: S3 — an @untestable scenario is listed with its reason and never counted as a pass
- Scenario: S4 — the lenses are functional plus every lens <arch>/CONSTRAINTS.md enforces, or only the lenses --lens names
- Scenario: S5 — a lens with no number or no tool in <arch>/CONSTRAINTS.md is skipped with its reason, never invented
- Scenario: S6 — a product with no screen (<ux>/NO-SURFACE.md) skips accessibility with that reason
- Scenario: S7 — the auditors run at once in fresh contexts, read-only, at the effort checks.reviewer-thinking gives, and never see each other's findings, the builder's reasoning or the eval
- Scenario: S8 — a failing scenario names its criterion id and the failed step in plain words, and points to /fix-work
- Scenario: S9 — one verdict per lens and overall (pass, fail, incomplete or skipped, each with its reason; a result an earlier run left is none), posted as one comment through the adapter's verbs
- Scenario: S10 — with human.validate-work on, nothing is posted before the person's plain yes; with it off, the skipped stop is recorded
- Scenario: S11 — performance is measured against <arch>/CONSTRAINTS.md's numbers for web pages, API responses, start-up and setup, and batch jobs; what was not measured is said so
- Scenario: S12 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in runs/approvals.md at each, and the verdict stays in its comment
- Scenario: S13 — the run changes no code, test, eval, <product>, <ux> or <arch>; the eval runs on a fresh copy of the project
- Scenario: S14 — at summary and full, a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S15 — with human.validate-work on, the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is
- Scenario: S16 — one script decides the settings: with checks.hidden-tests off, as at light, also for what is risky, the functional lens is "not run: hidden tests are off at light"; where a person set must-never only the "Must never" scenarios run; the verdict says in plain words what was checked and what was not, and never reads pass for more than was checked
- Scenario: S17 — no part of the command names a page of the context, no page is copied for it and no gatherer starts: each auditor, and the test engineer who maps the eval's names, asks the context for what its role must know and hands its work in as one thin form, the step library is found by the eval runner's script, and at summary and full the run proves that each asked and handed in
- Scenario: S19 — with --not-a-problem, a finding of an auditor that the person says is a false alarm, with their reason, is recorded in the issue's <review>/false-alarms.md with who raised it, who dismissed it, when and why, for /learn-work to turn into a lesson; with no reason nothing is recorded, and the posted verdict is not changed
- Scenario: S18 — with the hidden tests off, whatever other lens runs, the project's own test suite runs once on a fresh copy of the branch or the merged code; a failing suite fails the verdict, and a green one reads "the project's own tests, n passed", never the hidden check

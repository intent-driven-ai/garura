# /fix-work — design for #1076 (shown for approval; nothing built)

Built only from Garura's own design: BI-3 ("Defects are fixed test first too, quickly and without a full design")
and the capability "Fix defects test first" with its three features (understand the defect; write the tests that
prove it and show each fails; fix the code and run every test, then tidy it, without seeing the tests).

## Rebuild, not finish

Today's /fix-work does a different job from what BI-3 now asks:

| Today | BI-3 asks |
|---|---|
| tech-designer designs the fix with alternatives (design.yaml) and an execution plan the builder follows | no full design; "never a design document or steps for the builder" |
| the regression test is a YAML spec of grep or structural checks | code-level tests in the project's own test tool |
| the same agent that designs the fix writes the test | the test writer is never the builder; the builder never sees a test |
| quality-auditor runs the one regression test | a separate check runs every test of the project, on the test model |
| no link to the product model | the defect is matched to the feature it breaks; a defect no feature covers is named as a new need, not fixed |
| existing tests are not looked at | the tests that exist, and why they pass while the defect is there, are found; a test that expects the wrong result is corrected with its reason |

The play's job has changed, so by CLAUDE.md it is rebuilt with /build-play, reading the old play only for parts
worth keeping.

## The steps

1. Start: start-work on the defect's issue (an issue number, or a description that becomes the issue).
2. Understand the defect (test-engineer, on the test model): match it to the feature of the product model it
   breaks; find the project's tests for that behaviour and why they pass; find the root cause (file, logic, why it
   is wrong). Write two parts: the builder's part (the cause and what the fix changes, naming no test) and the test
   writer's part (each wrong result and the right one). A defect no feature covers stops here: it is named as a new
   need, and nothing is fixed.
3. Agree the fix (stop, only when the setting asks; off by default): show the technical lead the cause and what
   the fix changes.
4. Write the tests that prove it (test-engineer): at least one code-level test per wrong result, in the project's
   own test tool; correct each existing test that expects the wrong result, with its reason. The separate check
   records the project's tests first, then shows each new or corrected test failing. A test that passes goes back.
5. Fix the code (code-builder, on the builder model): from the builder's part only, in the order it chooses, never
   seeing a test, learning only which results still fail; up to the tries allowed, then back to the technical lead
   or the test writer.
6. Tidy: the builder tidies only the code it changed; the check shows every test of the project still passing and
   no test file changed since the first run.
7. Checks and end: the same script checks as /build-work (the builder's inputs, the session's reads of tests or
   evals flagged, no change to work items, plan files, statuses or the model).

No design step, no usage guide, no slice: those are /build-work's.

## What it reuses from /build-work (#1074)

- Scripts, copied into fix-work's own scripts folder: run_check.py (the separate check, fingerprints, the names of
  the results still failing), check_tests.py, check_builder_inputs.py, check_session_reads.py, build_work_common.py.
- Agents: test-engineer gains a second job (understand the defect); code-builder gains a fix mode (from the
  builder's part, no design).
- Skills: author-failing-tests gains a defect mode (tests from the wrong results; correct a test that expects the
  wrong result); author-code gains a fix mode.
- New skill: author-defect-analysis (understand the defect: feature, existing tests and why they pass, root cause,
  the two parts). It keeps what is worth keeping of author-rca.
- Retired from this play: author-fix-design, author-regression-test, and quality-auditor's verdict.

## Two choices

1. Where it ends. Today /fix-work runs the whole end sequence itself (commit, review, validate, merge) — position
   "both". /build-work stops before the end sequence. Recommendation: keep "both", because BI-3 asks for a fix
   "quickly", and the merge still stops for a person.
2. The "agree the fix" stop. BI-3 says the technical lead agrees the fix "when the project's setting asks for it".
   Recommendation: the setting exists and is off by default (today's gates.plays.fix-work is off), so a fix runs
   through unless a project turns it on.

Assumed: fix-work gets its own test-model (sonnet) and builder-model (opus) settings, like build-work.

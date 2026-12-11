# fix-work — ICE source

The clean ICE triple this play is compiled from. Update this and recompile via fix-play; never hand-edit the
compiled SKILL.md. Rebuilt with build-play under #1076 for BI-3 (Design → Code), capability "Fix defects test
first"; the earlier RCA-and-design fix-it ICE is replaced. Approvals of this ICE were given in advance by the product
owner on 2026-12-11 ("run all the way, dont ask me for approval unless you find a p1").

## Intent

A defect reported anywhere is fixed quickly and test first, with no full design. The developer who will write its
tests matches the defect to the feature of the product model it breaks, finds the tests the project already has for
that behaviour and why they pass while the defect is there, and finds its root cause: the file, the logic and why it
is wrong. That test writer then writes the tests that prove the defect, and a separate check shows each one fails
before any fix code. A builder who never sees a test changes the code from the cause and what the fix changes, in the
order it chooses, until the check's record shows every test of the project passing, and then tidies the code it
changed while they all stay passing. A defect no feature covers is named as a new need and not fixed. The play opens
the defect's issue with start-work and lands the fix through the end sequence, whose merge keeps its own stop.

### Constraints

- C1 — The run starts from one defect: an open issue named by its number, or a description that start-work turns
  into the issue. A closed issue or none stops the run with a plain message.
- C2 — The test writer matches the defect to the feature of the product model it breaks, finds the project's tests
  for that behaviour and why each passes while the defect is there, and finds the root cause: the file, the logic and
  why it is wrong. A defect that no feature covers is named as a new need for Specify the product, and nothing is
  fixed.
- C3 — The understanding comes from the report, the product model, and the project's code, history, tests and memory
  first, then Garura memory, then Phoenix memory, through the memory tool. A point none of them answers stays open with
  a memory update raised for a person to approve; nothing comes from what the agent knows by itself.
- C4 — The understanding writes only what the fix needs: a builder's part (the feature, the cause, the files the fix
  changes and what it changes) that names no test and no reason a test passes, and a test writer's part (each wrong
  result and the right one, and each existing test that expects the wrong result). It writes no design document and
  no steps for the builder, and changes no code and no test. A second defect found on the way is named for a person to
  report, not fixed.
- C5 — When the project's setting asks for it, no fix code is written before the technical lead agrees the fix. The
  stop is off by default; when it is off or skipped, the run records that the fix was not agreed by a person.
- C6 — The test writer, who understood the defect and is never its builder, writes at least one code-level test for
  each wrong result, or a line that says why it has none, in the project's own test tool and the way its tests are
  written, on the model or service the test model setting names. Each test calls the code and checks the right
  result, never the code's text. Each existing test that expects the wrong result is corrected, with its reason. The
  test writer never reads the builder's code, an eval, the hidden file or an ICE page.
- C7 — A separate check, which is never the builder, runs every test of the project through the project's own
  command, changes no code and no test, and takes each test file's fingerprint at its first run and its last. No fix
  code is written until every new or corrected test has failed on its record; a test that passes, or cannot run
  because of a fault of its own, goes back to the test writer.
- C8 — The builder changes the code from its own part only, in the order it chooses, on the model the builder model
  setting names, which is never the test model. It is never handed a test, a test file, the test writer's part, an
  eval, the hidden file or the evals folder; it never writes or changes a test; and it learns from the check only
  which results still fail. It changes only the files the understanding names, or writes why in the fix's record.
- C9 — After the tries the project allows, the builder stops, and the defect goes back to be understood again, the
  tests updated first; the same fix is never tried again with no new understanding.
- C10 — The defect is fixed only on the check's record: every test of the project passes, the check ran all of them
  and not only the new ones, and no test file changed between the first run and the last except a correction by the
  test writer with its reason. The builder then tidies only the code the fix changed, without changing what it does,
  and the check's record shows all of this still true.
- C11 — The fix's own steps change no work item, plan file, status or product-model page. A read of a test file or
  the evals folder by the builder is flagged in the run's evidence; the flag never stops the run.
- C12 — The run opens with start-work and lands through commit-work, review-work, validate-work and merge-work, each
  as its own step; the merge keeps its pinned stop for a person.
- C13 — Someone other than the builder decides the defect is fixed, by the check's records and the scripts' checks.
- C14 — Plain words and personas in everything a person reads; no real person's name.

### Failure conditions

- F1 — A defect goes on to be fixed with no feature of the product model named, or a defect no feature covers is
  fixed instead of named as a new need.
- F2 — The cause repeats the report's words or names no file and no logic, or a test that exists for the behaviour
  is left out or has no reason why it passes.
- F3 — The builder's part names a test or why one passes, or a design document or a list of steps was written, or the
  understanding changed code or a test.
- F4 — A part of the understanding has no source in the report, the model, the project or memory, or a point no tier
  answered was filled with a default or a guess.
- F5 — Fix code was written before the technical lead agreed the fix while the setting asked for it, or the stop was
  off or skipped and no record says so.
- F6 — A wrong result has no test and no line that says why; a test checks the code's text; a test that expected the
  wrong result was left as it was; the test writer read the builder's code, an eval, the hidden file or an ICE page,
  or is the builder; or the tests were written on another model than the test model setting names.
- F7 — Fix code was written before every new or corrected test failed on the check's record, or a test counted as
  failing passed or could not run.
- F8 — The builder was handed a test, a test file, the test writer's part, an eval, the hidden file or the evals
  folder, or a test changed, was weakened or went away with no reason from the test writer.
- F9 — The defect is called fixed while the check's record shows any test of the project failing, or when the check
  ran only the new tests, or with no check run after the tidy.
- F10 — A file outside the understanding changed with no reason, the tidy changed what the code does, or the same
  fix was tried again after the tries ran out with no new understanding.
- F11 — The fix's steps changed a work item, a plan file, a status or a product-model page, or a builder's read of a
  test file or the evals folder has no flag, or a flag stopped the run.
- F12 — A second defect found on the way was fixed instead of named for a person to report.
- F13 — The end sequence was skipped or run as one step, or the fix merged without the merge's pinned stop.

## Expectation

### Success scenarios

- S1 — (developer, a defect fixed) Given a shop's checkout where a guest's total is wrong when the same discount code
  is entered twice, when the developer runs /fix-work on its issue, then the understanding names the feature "Apply a
  discount code", two existing discount tests that pass because neither enters a code twice, and the function that
  adds a code again each time; the test writer writes two tests and the check shows both fail; the builder changes the
  one named file and the check finds every test of the project passing, also after the tidy. Measure: the test check
  reads ok, with every new test failing at the first run, every project test passing at the last and the tidy runs,
  and no test file changed.
- S2 — (developer, no feature covers it) Given a report that the checkout should split a bill between two cards, when
  the developer runs /fix-work on it, then the understanding names it as a new need for Specify the product and nothing
  is fixed. Measure: the understanding reads outcome new_need, and no test or code file changed.
- S3 — (developer, a test expects the wrong result) Given an existing test that asserts the wrong total, when the test
  writer writes the tests, then that test is corrected with its reason and fails on the check's first run. Measure: the
  harness lists the corrected test with its reason, and the test check accepts its changed fingerprint for that reason.
- S4 — (developer, the tries run out) Given a result that still fails after the tries allowed, when the builder stops,
  then the defect goes back to be understood again and the tests are updated first. Measure: the run's record holds a
  second understanding after the last try, and a new first run before the next fix code.
- S5 — (technical lead, the agree stop is on) Given a project whose setting asks for the stop, when the understanding
  is ready, then no fix code is written before the technical lead's yes. Measure: the gate record reads agreed, and
  the first code change comes after it.
- S6 — (developer, the builder reads a test) Given a builder session that opened a test file, when the run closes,
  then its evidence holds a flag that names the read and the run was not stopped. Measure: the session check lists the
  read, and the run reached the end sequence.
- S7 — (developer, a second defect) Given an understanding that finds a second, unrelated wrong result, when it is
  written, then the second defect is named for a person to report and not fixed. Measure: the understanding lists it
  under found on the way, and no test covers it.
- S8 — (developer, a test passes too early) Given a new test that passes at the check's first run, when the check
  runs, then it goes back to the test writer and no fix code is written until it fails. Measure: the check's record
  names it as sent back, and the first code change comes after its failing run.

### Done means

- D1 — the understanding check reads ok: a feature is named (or the outcome is a new need), the cause names a file and
  its logic, each existing test for the behaviour is listed with why it passes, and the builder's part names no test.
  check: { type: field_equals, file: "context/fix-work/understanding-check.json", field: "ok", equals: true }
- D2 — the test check reads ok: every new or corrected test failed at the first run, every test of the project passes
  at the last and the tidy runs, and no test file changed except a reasoned correction (or the outcome is a new need).
  check: { type: field_equals, file: "context/fix-work/test-check.json", field: "ok", equals: true }
- D3 — the builder's inputs check reads ok: nothing handed to the builder held a test, the test writer's part, an eval
  or the evals folder.
  check: { type: field_equals, file: "context/fix-work/builder-inputs-check.json", field: "ok", equals: true }
- D4 — the scope check reads ok: the files the fix changed are the ones the understanding names or carry a reason, and
  the fix's steps changed no work item, plan file, status or model page.
  check: { type: field_equals, file: "context/fix-work/scope-check.json", field: "ok", equals: true }
- D5 — the agree stop is settled: the technical lead agreed the fix, or the record says it was off or skipped.
  check: { type: field_equals, file: "context/fix-work/fix-gate.json", field: "settled", equals: true }

### Recovery (one per failure condition)

- REC1 (F1) — stop the fix; name the feature the defect breaks, or record the defect as a new need for Specify the
  product and take back any fix. Handoff: autonomous.
- REC2 (F2) — understand the defect again: trace the cause to a file and its logic, and list each existing test with
  why it passes. Handoff: autonomous.
- REC3 (F3) — rewrite the builder's part without tests or reasons tests pass; delete the design document or the steps;
  undo any code or test the understanding changed. Handoff: autonomous.
- REC4 (F4) — take out the part with no source or the default, mark it open and raise a memory update. Handoff:
  autonomous.
- REC5 (F5) — take out the fix code written before the agreement, show the understanding to the technical lead and
  wait; record the off or skipped stop. Handoff: human.
- REC6 (F6) — have the test writer add the missing test or the reason, rewrite a test that checks the code's text,
  correct the test that expects the wrong result, and write the tests on the test model. Handoff: autonomous.
- REC7 (F7) — take out the fix code written too early and run the check until every new or corrected test fails.
  Handoff: autonomous.
- REC8 (F8) — rebuild the builder's contract from its own part only; put each test back to its first-run version, or
  have the test writer give the reason. Handoff: autonomous.
- REC9 (F9) — run the check over every test of the project, and after the tidy; fix until all pass. Handoff:
  autonomous.
- REC10 (F10) — undo the change outside the understanding or add its reason; undo a tidy that changed what the code
  does; after the tries, understand the defect again before another fix. Handoff: human.
- REC11 (F11) — undo the change to the work item, plan file, status or model page; add the missing flag, or take out
  a flag that stopped the run and let it go on. Handoff: autonomous.
- REC12 (F12) — undo the fix of the second defect and name it for a person to report. Handoff: autonomous.
- REC13 (F13) — run each end play as its own step, and hold the merge for its pinned stop. Handoff: human.

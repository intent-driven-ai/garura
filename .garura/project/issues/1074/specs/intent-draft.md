# build-work — intent draft (step 1 of /build-play, #1074)

Rewritten 2026-12-11 to the redesign the product owner approved: built from BI-3's own feature pages
(Gather the work under a chosen plan item, Design the work, Build the work test first, and Keep the evals
from the builder), with no outside practices.

## Intent

A technical lead names one item of a plan by its ID, at any level of the plan. /build-work gathers that item and
every item under it from the plan, collects each story's context from its guidance, and designs every story, chore
and spike, and the technical lead confirms the design. A test writer who is never the builder then writes the tests
for every expectation, and a separate check shows each one fails. The builder writes all the code from its own
part, the collected context and the design, in the order it chooses and without ever seeing a test, until the
check's record shows every test passing; then it tidies the code without changing what it does, and adds the built
work to the slice's usage guide. The play does not commit, raise or merge the work; the end sequence does that
after it. It never changes a work item, a plan file, a status or the product model, and no part that builds the
work is given the evals.

### Constraints

- C1 — The run starts from one plan item that the technical lead names by its ID, at any level of the plan. An ID
  that no plan file holds stops the run with a plain message.
- C2 — Only the plan file's tree and its marks say what is under the named item; no item is found by its title and
  no ID is guessed, and the tracker is read only through the tool that knows it. The run gathers the named item and
  every item under it, every level down, with its text and status, and nothing from outside that tree. Each gathered
  story is split so the builder's part holds its goals, limits and Context guidance, and the test writer's part holds
  its expectations.
- C3 — Each story's Context guidance is turned into the context it points to, collected through the memory tool from
  the project's code and memory first, then Garura memory, then Phoenix memory, each part with its source. Only when
  no tier answers is it researched, and the research is used only after a person approves it as a memory update.
  Nothing the guidance's Never read line names is collected, and a part that no tier answers stays open with no
  default and no guess.
- C4 — Every story, chore and spike under the item is designed before any test or code: a technical part that names
  its components, classes, functions, data model, interfaces, libraries, reusable patterns and files, drawn as
  diagrams in the project's design style that a CTO who is not hands-on can read; and a surface part that says what
  a person or system sees and does on its one surface and shows each screen as the project's screen design setting
  says, or a line that says why it has none. Sample code is written only when the sample code setting is on.
- C5 — The design follows the project's architecture and technology, its declared surface with its guidelines and
  design system, the approved deployment design and the environments, and never changes them. A need they do not
  cover is named as a gap for the capability that owns it, and the work goes on. Each choice names its source and
  the other ways weighed.
- C6 — No test and no code is written before the technical lead confirms the design. This stop is on by default; a
  person can skip it for one run with the gate's key, and the run then records that the design was not confirmed.
- C7 — A test writer who is never the builder of the same work writes at least one code-level test for every
  expectation of each story, or a line that says why it has none, from the test writer's part and the design, in the
  project's own test tool, on the model or service the test model setting names. The test writer never reads the
  builder's code.
- C8 — A separate check, which is never the builder, runs the tests through a tool on the model or service the test
  model setting names, changes no code and no test, and takes each test file's fingerprint at its first run and its
  last. No code is written until every test for the work has failed on the check's record; a test that passes, or
  cannot run because of a fault of its own, goes back to the test writer.
- C9 — The builder writes all the code for every story, chore and spike under the item, from its own part, each
  story's collected context and the design, in the order it chooses. It is never handed a test, a test file, the test
  writer's part, an eval, the hidden file or the evals folder; it never writes or changes a test; and it learns from
  the check only which expected results still fail. It sends each departure from the design back to the technical
  lead with its reason, and sends an expected result it cannot make pass after the tries allowed back to the
  technical lead or the test writer.
- C10 — The build is done only on the check's record: every test for the work and every test the project already had
  that passed before the build passes, and no test file changed between the check's first run and its last. The
  builder then tidies the code where it needs it, without changing what it does or a name or interface the design
  gave, and the check's record shows all of this still true.
- C11 — The builder adds the built work's part to the slice's one usage guide, in the guides folder of the slice's
  home plan and never in the evals folder: what kind of surface the slice is on, how to reach it, and the steps a
  person takes for each built story, with the real names of the commands, pages and fields the work made. The guide
  holds no test result and no expected result, and a part already there changes only when what it describes changed.
- C12 — No part that builds the work is given, or names in its inputs, an eval, the hidden file or the plan's evals
  folder. A check of the build session's record flags each read of the evals folder or a test file in the run's
  evidence; the flag never stops the build, and a clean session gets no flag.
- C13 — The run changes no work item, plan file, status or product-model page. It opens its work with start-work,
  under the plan's branch, and does not commit, raise, review or merge; the end sequence does that after it.
- C14 — Someone other than the builder decides the work is built, by comparing the check's records with the tests
  for the work, and by reading what the builder was handed and the build session's record.
- C15 — Plain words and personas in everything a person reads; no real person's name.

### Failure conditions

- F1 — An item under the named item in the plan file is missing from the gathered tree, or an item from outside its
  tree is in it, or an item was found by its title or a guessed ID.
- F2 — The builder's part, or anything handed to the builder, holds a story's expectations, an eval or a test, or
  names an ICE page, the hidden file or the evals folder.
- F3 — A part of the collected context has no source in the project, in memory or in a memory update a person
  approved; or a part no tier answered was filled with a default or a guess; or something the Never read line names
  was collected.
- F4 — A story, chore or spike under the item has no technical part drawn as diagrams, or no surface part and no line
  that says why; or the design covers an item from outside the tree.
- F5 — A choice in the design breaks or changes a project standard, or has no source.
- F6 — A test or code was written before the technical lead confirmed the design while the stop was on, or the stop
  was skipped and no record says so.
- F7 — An expectation of a story under the item has no test and no line that says why; or the test writer read the
  builder's code or is the builder of the same work; or the tests were written or run on another model or service
  than the test model setting names, or run by the builder or by an agent's judgment instead of the tool.
- F8 — Code for the work was written before every test for it failed on the check's record, or a test counted as
  failing passed or could not run.
- F9 — A test changed, was weakened or went away between the check's first run and its last, or the builder wrote or
  changed a test.
- F10 — The work is called built while the check's record shows a test for it, or a test the project already had
  that passed before the build, failing, or with no check run after the tidy; or the tidy changed what the code does,
  code outside the work, or a name or interface the design gave.
- F11 — A built story has no steps in the usage guide, or the guide names a command, address or field the build did
  not make, or holds a test result or an expected result, or is written in the evals folder or kept twice.
- F12 — A build session read the evals folder or a test file and the run's evidence has no flag that names the read,
  or a clean session got a flag, or the flag stopped the build.
- F13 — The run changed a work item, a plan file, a status or a product-model page, or committed, raised or merged
  the work.

### Not in this rebuild

- BI-3's "Update the tests and the code as the work changes", which also holds the fix round after validation. This
  rebuild builds an item once; a second run resumes where the first stopped.

## Expectation

### Success scenarios

- S1 — (technical lead, one story built) Given a plan whose story has two expectations, its Context guidance and a
  confirmed slice, when the technical lead runs /build-work on the story and confirms the design, then the test writer
  writes at least two tests, the check shows each one failing, the builder builds until every test passes, tidies,
  and adds the story's steps to the slice's usage guide. Measure: the check's record shows every test for the work
  failing at its first run and passing at its last, every test the project had before still passing, and each test
  file's fingerprint the same at the first run and the last.
- S2 — (technical lead, a whole epic) Given an epic whose tree holds a Feature issue, two stories, a chore under one
  story and a bug under the other, when the technical lead runs /build-work on the epic, then the gathered tree holds
  exactly those items and nothing from another epic. Measure: the tree check reads ok against the plan file's tree.
- S3 — (technical lead, design sent back) Given a design shown for confirmation, when the technical lead asks for a
  change, then the design is drawn again with the change and shown again, and no test or code exists until they
  confirm. Measure: the first test file was written after the recorded confirmation.
- S4 — (technical lead, stop skipped) Given the design stop on, when a person skips it for one run with the gate's
  key, then the build goes on and the run's record says the design was not confirmed. Measure: the gate record reads
  skipped, with who skipped it.
- S5 — (developer, a test passes too early) Given a test that passes at the check's first run, when the check runs,
  then that test goes back to the test writer and no code is written until it fails. Measure: the check's record
  names the test as sent back, and the first code change comes after its failing run.
- S6 — (technical lead, the builder departs from the design) Given a builder that finds the design's interface cannot
  carry a needed field, when it meets this, then it sends the departure with its reason to the technical lead and
  waits for the answer. Measure: the run's record holds the departure, its reason and the technical lead's answer
  before the code that departs.
- S7 — (technical lead, context no tier answers) Given a story whose guidance points to a rule that no memory tier
  holds, when the context is collected, then that part stays open with no default, a memory update is raised, and the
  rest of the context is collected. Measure: the collected context lists the part as open, and a memory update
  names it.
- S8 — (technical lead, a read of the evals) Given a build session that read a file in the evals folder, when the run
  closes, then its evidence holds a flag that names the read, and the build was not stopped. Measure: the session
  check lists the read; the run reached its done check.
- S9 — (technical lead, a run stopped part way) Given a run that stopped after the tests failed on the check's record,
  when the technical lead runs /build-work on the same item again, then the run goes on from the build, and no test
  is written again. Measure: each test file's fingerprint equals its fingerprint from the first run.
- S10 — (anyone, a wrong ID) Given an ID that no plan file holds, when a person runs /build-work with it, then the run
  stops with a plain message and makes nothing. Measure: the run's record lists the ID as not found, and no design,
  test or code exists.

### Done means

- D1 — the tree check reads ok: the gathered tree is the plan file's tree under the named item, nothing more, and the
  builder's part holds no expectation and names no ICE page, eval, hidden file or evals folder.
  check: { type: field_equals, file: "context/build-work/tree-check.json", field: "ok", equals: true }
- D2 — the design stop is settled: the technical lead confirmed the design, or the skip is recorded.
  check: { type: field_equals, file: "context/build-work/design-gate.json", field: "settled", equals: true }
- D3 — the check's record reads ok: every test for the work failed at its first run and passed at its last, every
  test the project had before still passes after the tidy, and no test file's fingerprint changed.
  check: { type: field_equals, file: "context/build-work/test-check.json", field: "ok", equals: true }
- D4 — the builder's inputs check reads ok: nothing handed to the builder holds a test, the test writer's part, an
  eval, the hidden file or the evals folder.
  check: { type: field_equals, file: "context/build-work/builder-inputs-check.json", field: "ok", equals: true }
- D5 — the usage guide check reads ok: each built story has its steps in the slice's one guide, in its home plan's
  guides folder, with no test result or expected result.
  check: { type: field_equals, file: "context/build-work/guide-check.json", field: "ok", equals: true }
- D6 — the write guard reads ok: the run changed no work item, plan file, status or product-model page, and made no
  commit.
  check: { type: field_equals, file: "context/build-work/guard-report.json", field: "ok", equals: true }

### Recovery (one per failure condition)

- REC1 (F1) — gather the tree again from the plan file's tree and marks only, and drop each item from outside it.
  Handoff: autonomous.
- REC2 (F2) — rebuild the builder's part from the story's goals, limits and Context guidance only, and hand it to the
  builder again. Handoff: autonomous.
- REC3 (F3) — take out the part with no source, the default or the guess, and what the Never read line names; mark a
  part no tier answers as open and raise a memory update. Handoff: autonomous.
- REC4 (F4) — design the missing story, chore or spike, or add the line that says why it has no surface; drop the
  part from outside the tree. Handoff: autonomous.
- REC5 (F5) — take the choice back to what the project's standards allow, or name the need as a gap for the
  capability that owns it; add the missing source. Handoff: autonomous.
- REC6 (F6) — take out the tests and code written before the confirmation, show the design, and wait for the
  technical lead's answer; record a skip that was not recorded. Handoff: human.
- REC7 (F7) — have the test writer write the missing test, or the line that says why; write or run the tests again on
  the model or service the setting names, through the tool. Handoff: autonomous.
- REC8 (F8) — take out the code written too early, run the check until every test fails on its record, then build
  again. Handoff: autonomous.
- REC9 (F9) — put each test back to its first-run version and run the check again; a test that must change goes back
  to the test writer with its reason. Handoff: autonomous.
- REC10 (F10) — build or tidy again until the check's record shows every test passing, the project's earlier tests
  passing, and the design's names and interfaces kept; an expected result that cannot pass after the tries allowed
  goes to the technical lead or the test writer. Handoff: human.
- REC11 (F11) — write the missing steps with the real names the build made, take out test results and expected
  results, and keep the guide once, in its home plan's guides folder. Handoff: autonomous.
- REC12 (F12) — run the session check again, add the missing flag or take out the wrong one, and let the build go on.
  Handoff: autonomous.
- REC13 (F13) — undo each change to a work item, plan file, status or product-model page, and take back a commit;
  leave the work for the end sequence. Handoff: human.

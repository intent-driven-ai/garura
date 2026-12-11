# build-work — the run's files and contracts (#1074)

Every step of /build-work reads and writes these files. Paths are relative to the run's working folder
`W = {stm_base}{issue}/context/build-work/` unless they say otherwise. `{stm_base}` comes from preflight.py
(`.garura/project/issues/`). The project's own code and tests live in the repository as usual.

All JSON files are UTF-8, pretty-printed, and every check file carries `"ok": true|false` and `"problems": [ ... ]`
(each problem a plain sentence). Every script: paths in by flags, files out, one JSON line on stdout, exit 0 ok /
1 a check failed / 2 an error (bad input, missing file). No script runs an agent. Scripts use only the Python 3
standard library (PyYAML is allowed only where the existing copied scripts already use it).

## 1. The item and its tree

- `item.json` — written by `find_item.py --plans-dir <plans_base> --id <ID> --out W/item.json`.
  `{ "id": "1234", "found": true, "plan_id": "788", "plan_file": ".garura/project/plans/788/plan.md",
     "kind": "epic|feature|story|chore|bug|spike", "title": "...", "error": null }`.
  An ID no plan file holds: `found: false`, `error: "no plan holds #1234"`, exit 1.
  The plan files are read with the plan tool's loader (`.garura/core/tools/plan/plan.py`: `load_plans`, `walk`),
  imported by path; when the tool is not installed, exit 2 naming it.

- `tree.json` — written by `gather_tree.py --item W/item.json --plans-dir <plans_base> --config .garura/core/config.yaml
  --out-dir W/`. Holds the named item and every node under it in the plan file's tree, every level down, and nothing
  else: `{ "root": "1234", "plan_id": "788", "items": [ { "id", "kind", "title", "status" (from the plan file),
  "parent", "tracker_state" (open|closed, from the tracker) } ] }`. Items come only from the plan file's tree and
  marks; never a title search. Each item's text is read from the tracker named by `trackers.work` through
  `scripts/platform_adapter.py` (the verb that reads one issue's body), one issue at a time.
  For each item it also writes:
  - `W/parts/builder/<id>.md` — for a story: its goals, its limits and its Context guidance (the "Context guidance"
    section, Read / Never read / Persona / In / Out lines), copied as they are; for a chore, bug or spike: its body
    with any "Expectations" section taken out; for an epic or Feature issue: its title and its scope of work with
    the expectations taken out.
  - `W/parts/tests/<id>.md` — for a story (and a Feature issue that holds expectations): its expectations only.
  How the sections are found: the Feature issue / story body shape written by /shape-plan's author-work-items
  (headings "Goals", "Limits", "Expectations", "Context guidance"; read those headings case-insensitively; a body
  with no Expectations heading gives an empty test part and a problem line).
  It also writes `W/tracker-snapshot.json`: each item's title, state and body sha256, for the guard at the end.
  And it writes `W/slice.json`: for each Feature issue in the tree (and the Feature issue the named item sits under,
  when it sits under one), its exact line `Represents: <feature id>` (else the plan file's `represents` mark) is
  looked up in the spine's `slices:` entries (`.garura/product/product-os/_spine.yaml`, `--spine` to override), and
  each slice whose `feature_refs` holds it is written as `{ "slices": [ { "id", "slug", "title" (the slice record's
  name, else the slug), "surface" (the entry's `vertical`), "home_plan" (the issue number of the slice's first
  intent, `bi-<n>` gives `<n>`), "stories": [<story ids of the tree under that Feature issue>] } ] }`. It never
  reads a slice's hidden file or an evals folder.

- `tree-check.json` — `check_tree.py --tree W/tree.json --plans-dir <plans_base> --parts W/parts/ --out W/tree-check.json`.
  ok when: the ids in tree.json equal the ids under the root in the plan file (re-read independently); every
  builder part exists; no builder part holds an Expectations section, or names `evals/`, `failure-and-recovery`,
  `ice.md`, "hidden file" or an eval file name (`eval.` + `.feature.md`).

## 2. Context

- `W/context/<story-id>.md` — written by tech-designer through the memory tool, one per story: each part of the
  Context guidance's Read line turned into the context it points to. Each part is a section `### <part>` with a
  line `Source: <tier>:<path>:<start>-<end>` (tier is short-term | garura | phoenix | project, where project means
  the project's own code: `project:<repo path>:<lines>`) or `Source: memory update <mu-id> (approved)`, or the
  line `Open: no tier answers; memory update <mu-id> raised` and no other text.
- `context-check.json` — `check_context.py --context-dir W/context/ --parts W/parts/builder/ --out W/context-check.json`.
  ok when: every section has exactly one Source or Open line; an Open section has no other text; no section's
  text or source path names anything the story's "Never read" line names, or an ICE page, the evals folder, the
  hidden file or an eval file.

## 3. Design

- `W/design.md` — written by the author-work-design skill (through tech-designer). One section per item in the
  tree that is a story, chore or spike: `## <id> — <title>` with `### Technical` (holding at least one fenced
  ```mermaid block when the design style is mermaid), `### Surface` (or the line `No surface: <reason>`),
  `### Choices` (each choice a bullet: `- <choice> — source: <source> — other ways weighed: <...>`), and
  `### Gaps` (a bullet per gap, `- <need> — for <capability>`, or `none`). Sample code only under `### Sample code`
  and only when the sample-code setting is on.
- `design-check.json` — `check_design.py --design W/design.md --tree W/tree.json --config .garura/core/config.yaml
  --out W/design-check.json`. ok when: each story/chore/spike in the tree has a section, and no section is for an
  id outside the tree; each has Technical with a diagram in the set style, Surface or a "No surface:" line,
  Choices where every bullet has `source:`; no `### Sample code` when the setting is off; the design holds no
  Expectations section, no Gherkin line (a line that starts, after optional spaces or a list mark, with `Given `,
  `When `, `Then `, `And `, `Scenario:` or `Feature:`; the same words inside ordinary sentences are fine), no test
  code fence named test, and names no evals folder, hidden file or ICE page.

- `design-gate.json` — `design_gate.py resolve --config .garura/core/config.yaml --skip-arg "<the run's --skip-design-confirm, true|false>"
  --out W/design-gate.json` then later `design_gate.py record --gate W/design-gate.json --answer confirmed|sent_back
  --by "<persona>" --note "<text>"`. Resolve reads `gates.plays.build-work`, then `gates.classes.standard`, then
  `gates.default` (absent ⇒ on). States: `waiting` (on/pinned/conditional), `skipped_by_config` (off),
  `skipped_by_key` (the run's skip argument). Record appends the answer to `answers[]` with a UTC time.
  `settled` is true when the last answer is `confirmed`, or the state is a skip (its record says the design was not
  confirmed and who skipped it). `confirmed_at` holds the time of the confirming answer.

## 4. Tests

- `W/harness.json` — written by test-engineer: `{ "test_command": "<the project's own command>",
  "report": { "format": "junit-xml", "path": "<repo path the command writes>" }, "cwd": ".",
  "test_files": ["<repo path>", ...],  "tests": [ { "id": "<suite::name as the report names it>",
  "file": "<repo path>", "covers": "<story-id>", "expectation": <n>, "expected_result": "<a short plain name of the expected result,
  no test code>" } ], "no_test": [ { "story": "<id>", "expectation": <n>, "why": "<reason>" } ] }`.
  `expectation` is the 1-based number of the expectation within its story's test part (`W/parts/tests/<story-id>.md`,
  counting its expectation bullets in order). Every (story, expectation number) pair in `W/parts/tests/` has a test
  in `tests[]` or a line in `no_test[]`.

- `run_check.py --harness W/harness.json --run first|again|last|tidy --out-dir W/check/` — the separate check. Runs
  `test_command` in `cwd` with a time limit (`--timeout`, default 900 s), reads the JUnit XML report, and writes
  `W/check/run-<n>.json` (n counts up): `{ "run": "first|again|last|tidy", "at": "<UTC>", "exit": <int>,
  "results": { "<test id>": "pass|fail|error|missing" }, "fingerprints": { "<test file>": "<sha256>" },
  "head": "<git HEAD sha>", "dirty_code_files": [<paths changed vs HEAD outside test_files>] }`.
  It never changes a file except its own record and the report the command writes.
  It also writes `W/failing.json` for the builder: `{ "still_failing": ["<expected_result name>", ...] }` — names
  only, never a test id, file or code.
  Before the test writer writes anything, the play runs the check once with `--run baseline`: it records the
  project's earlier tests and their results in `W/check/baseline.json` (with `test_command` and `report` taken from
  harness.json, which the test-engineer writes first with an empty `tests[]`).
  - Runs: `baseline` (before any new test), `first` (new tests written), `again` (each builder round), `last`
    (builder says done), `tidy` (after the tidy).
  - A test of harness.tests that passes or errors at `first` is listed in `W/check/sent-back.json` with its
    reason; the play sends it back to the test writer, who fixes it, and `first` runs again.

- `test-check.json` — `check_tests.py --harness W/harness.json --parts W/parts/tests/ --check-dir W/check/
  --out W/test-check.json`. ok when:
  1. every (story, expectation number) pair in the test parts has at least one test in harness.tests (by `covers`
     and `expectation`) or a no_test line (same `story` and `expectation`) with a why;
  2. the last `first` run shows every harness test `fail` (not error, not missing, not pass);
  3. the first run that shows any code change (`dirty_code_files` non-empty, or a new head) comes after that
     `first` run (red before any code);
  4. the `last` and the `tidy` runs show every harness test `pass` and every baseline test that passed at
     `baseline` still `pass`;
  5. every test file's fingerprint is the same in the `first` run and the `tidy` run, and no test file went away;
  6. a `tidy` run exists.

## 5. Build

- Each builder hand-off writes `W/contracts/builder-<n>.json` (the JSON contract the play sends code-builder):
  `{ "task": "...", "inputs": { "design": "W/design.md", "builder_parts": "W/parts/builder/", "context":
  "W/context/", "still_failing": "W/failing.json" }, "avoid_paths": [<glob patterns>], "outputs": { "report": "W/build/report-<n>.json",
  "departure": "W/build/departure-<n>.json" } }`.
- `builder-inputs-check.json` — `check_builder_inputs.py --contracts W/contracts/ --harness W/harness.json --out
  W/builder-inputs-check.json`. ok when: no value in any builder contract is, or is under, `W/parts/tests/`,
  `W/harness.json`, `W/check/`, a test file of harness.test_files, the plan's evals folder
  (`.garura/project/plans/<id>/evals/`), or names `failure-and-recovery`, `ice.md`, `eval.`; and the files it
  names (design.md, the builder parts, context) hold no test id from harness.tests and no Expectations section.
  `avoid_paths` (optional) lists glob patterns of the project's test folders and test file names (for example
  `"tests/**"`, `"**/*.test.ts"`), which the play derives from harness.json test_files' folders and file-name
  patterns. Patterns are allowed; an exact test file path from harness.test_files in it fails the check.
- `W/build/departure-<n>.json` — written by code-builder only when the design cannot hold: `{ "what", "why",
  "design_section": "<id>" }`. The play shows it to the technical lead and records the answer with
  `design_gate.py record` in a `departures[]` list in `W/departures.json` (`departure`, `answer`, `by`, `at`).
- Tries: `build-work.tries` (default 3) builder rounds while `failing.json` is not empty; then each name still
  failing goes to the technical lead or the test writer, recorded in `W/escalations.json`.

## 6. Usage guide

- The slice's one guide: `.garura/project/plans/<home-plan-id>/guides/<slice-slug>.md` (home plan = the plan the
  item's tree is in). Written by the author-usage-guide skill (through code-builder): `# <slice title>`,
  `Surface: <kind>`, `How to reach it: ...`, then one section per built story `## <story-id> — <title>` with its
  steps. It holds no expected result and no test result ("should" in a sentence is fine).
- `guide-check.json` — `check_guide.py --guide <guide path> --tree W/tree.json --slice W/slice.json --plans-dir
  <plans_base> --out W/guide-check.json`. ok when: the guide path is `<plans_base><home_plan>/guides/<slug>.md` for a
  slice in slice.json, and not under `evals/`; there is one guide file for the slice; each built story in the tree
  has a `## <id>` section with at least one step; no line holds an "expected result" phrase or a pass/fail count;
  and there is no Gherkin line (as in the design check).

## 7. Reads of the evals, and the guard

- `session-reads.json` — `check_session_reads.py --stamp {stm_base}{issue}/status/session-stamp-build-work.json
  --harness W/harness.json --plans-dir <plans_base> --out W/session-reads.json`. Reads the session ledger (JSONL)
  from the stamp's start offset to its end, finds every tool call whose path or command names the evals folder or
  a test file of harness.test_files made in a builder sub-agent's turn (or any turn, when the ledger cannot tell
  them apart — then say so in `note`), and writes `{ "ok": true, "flags": [ { "path", "at" } ], "note" }`. It always
  exits 0: a flag never stops the build. With no ledger it writes `ledger: null` and no flags.
- `guard-report.json` — `check_guard.py --snapshot W/tracker-snapshot.json --config .garura/core/config.yaml
  --start-head <sha> --repo . --out W/guard-report.json`. It does the write check itself (no scoped_write_guard.py:
  /build-work never writes the product model, and that copy would make the linter treat it as a direct-model-write
  play). It lists every path changed since the start head under `.garura/product/` and `.garura/project/plans/`
  (`git diff --name-status --no-renames <start-head>` plus untracked files) in `changed`. ok when: the only changes
  there are files added or modified under `.garura/project/plans/*/guides/`; every tracker item's title, state and
  body sha256 equals the snapshot (re-read through the platform adapter); and HEAD equals the start head (no commit).

## 8. Status

- `{stm_base}{issue}/status/build-work.json` — the step markers for resume: `{ "steps": { "T1": "done", ... },
  "start_head": "<sha>" }`.

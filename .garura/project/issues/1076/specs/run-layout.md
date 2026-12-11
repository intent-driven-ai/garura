# fix-work — the run's files and contracts (#1076)

Same conventions as /build-work's run layout (`.garura/project/issues/1074/specs/run-layout.md` on main): every
check file carries `ok` and `problems`; scripts take paths by flags and write files; exit 0 ok / 1 a check failed /
2 an error; standard library only; no script runs an agent. `W = {stm_base}{issue}/context/fix-work/`.

Every check script below accepts the understanding's `outcome`. When `W/understanding.json` reads
`"outcome": "new_need"`, the checks that have nothing to check (test, builder inputs, scope) write `ok: true` with
`"note": "new need: nothing fixed"` — but only after confirming that no test or code file changed since the start
head.

## 1. The understanding

Written by the test-engineer through the `author-defect-analysis` skill:

- `W/understanding.json` — `{ "outcome": "fix" | "new_need", "feature": { "id", "page" } | null, "new_need": "<text>" |
  null, "cause": { "file", "logic", "why" }, "existing_tests": [ { "id", "file", "why_it_passes" } ],
  "files_to_change": [ "<repo path>" ], "found_on_the_way": [ "<second defect, for a person to report>" ],
  "sources": [ { "part", "source" } ], "open": [ { "point", "memory_update" } ] }`.
- `W/parts/builder.md` — the feature, the cause, the files to change and what the fix changes. No test id, no test file
  name, no reason a test passes, no "Expectation", no steps list.
- `W/parts/tests.md` — each wrong result and the right one (`## Wrong result 1`, ...), and each existing test that
  expects the wrong result.

- `understanding-check.json` — `check_understanding.py --understanding W/understanding.json --parts W/parts/
  --spine .garura/product/product-os/_spine.yaml --repo . --out W/understanding-check.json`. ok when: outcome is
  `fix` with a feature id that exists in the spine's features, or `new_need` with a non-empty new_need; for `fix`: the
  cause names a file that exists and a non-empty logic and why, and the logic is not the report's words copied (the
  cause text and the report share no 12-word run — the report is `--report <file>`); every existing test has a
  why_it_passes; files_to_change is non-empty and each exists; the builder's part names no id or file from
  existing_tests, no `test_`/`.test.`/`_test.`/`spec.` file, no "Expectation" heading and no numbered steps list;
  every `sources` entry is non-empty; no `open` entry lacks a memory_update.

## 2. The agree stop

- `fix-gate.json` — `fix_gate.py resolve --config .garura/core/config.yaml --skip-arg <true|false> --by <persona>
  --out W/fix-gate.json`, then `fix_gate.py record --gate W/fix-gate.json --answer agreed|sent_back --by <persona>
  --note <text>`. Reads `gates.plays.fix-work`, then `gates.classes.standard`, then `gates.default`. `off` →
  `skipped_by_config` (settled true, the record says the fix was not agreed by a person); `on|pinned|conditional` →
  `waiting`; the run's `--skip-agree` → `skipped_by_key` unless pinned. `settled` true when agreed or skipped.
  (This is /build-work's design_gate.py with the words changed: same logic.)

## 3. Tests and the check

- `W/harness.json` — as /build-work's, plus each test's `wrong_result` (the number in parts/tests.md) instead of
  `covers`/`expectation`, and a `corrected` list: `[ { "id", "file", "reason" } ]` for existing tests the test writer
  changed.
- `run_check.py` — /build-work's, unchanged (baseline, first, again, last, tidy; fingerprints; failing.json;
  sent-back.json).
- `test-check.json` — `check_tests.py --harness W/harness.json --parts W/parts/tests.md --check-dir W/check/
  --understanding W/understanding.json --out W/test-check.json`. /build-work's rules, with: coverage is every wrong
  result in parts/tests.md (by number) has a test or a no_test line; a corrected test may differ in fingerprint
  between `baseline` and `first` when it is in `corrected` with a reason, never after `first`; the `last` and `tidy`
  runs must hold every test of the project (the baseline's tests and the new ones), all passing — a run that holds
  fewer tests than the baseline plus the new ones fails ("ran only part of the project's tests").

## 4. The builder

- Builder contracts `W/contracts/builder-<n>.json`: inputs `builder_part: W/parts/builder.md`, `still_failing:
  W/failing.json`, `avoid_paths`; outputs `W/build/report-<n>.json` (with `files_changed` and `reasons` for any file
  outside files_to_change).
- `check_builder_inputs.py` — /build-work's, with `W/parts/tests.md` and `W/understanding.json` (it lists the
  existing tests) added to what a builder contract may not name.
- Tries: `fix-work.tries` (default 3). After them the play sends the defect back to Step 2 (understand again); the
  second understanding is `W/understanding-2.json` etc.; `W/rounds.json` records each round and each new first run.

## 5. Scope and reads

- `scope-check.json` — `check_scope.py --understanding W/understanding.json --reports W/build/ --start-head <sha>
  --snapshot W/tracker-snapshot.json --config .garura/core/config.yaml --harness W/harness.json --repo . --out
  W/scope-check.json`. ok when: every file changed since the start head (git diff and untracked, outside
  `.garura/project/issues/`) is in files_to_change, or in harness test_files, or named with a reason in a build
  report; nothing under `.garura/product/` or `.garura/project/plans/` changed; the issue's title, state and body
  sha256 equal the snapshot (taken at Step 2 through the platform adapter; `--issues-json` for tests); HEAD equals the
  start head (the fix's own steps commit nothing; the end sequence commits after the check).
- `check_session_reads.py` — /build-work's, unchanged.

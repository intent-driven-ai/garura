## What this changes

/fix-work is rebuilt for BI-3 (Design → Code), capability "Fix defects test first". A developer runs `/fix-work <issue>` on a defect. The test writer (on Sonnet) matches the defect to the feature of the product model it breaks, finds the tests that exist and why they pass while the defect is there, and finds the root cause (file, logic, why). A defect no feature covers is named as a new need and not fixed. The test writer then writes the tests that prove the defect, and a separate check shows each one fails before any fix code. A builder (on Opus) who never sees a test changes the code from its own part until the check finds every test of the project passing, then tidies what it changed. After the tries allowed, the defect is understood again before another fix. The technical lead agrees the fix only when the project's setting asks for it (off by default). The play still opens its issue with /start-work and lands the fix through commit, review, validate and merge; the merge keeps its own stop.

The old play designed the fix with alternatives, handed the builder a step-by-step plan, tested it with a spec of text checks and accepted it on one reviewer's run of one test. BI-3 asks for no full design, real tests in the project's own tool, and a builder who never sees them, so the play was rebuilt with /build-play.

## What is in it

- The play: a new ICE (14 constraints, 13 failure conditions, 8 scenarios, 5 Done means), the compiled SKILL.md, the stop condition, 9 scripts (5 adapted from /build-work) with 42 tests.
- Skills: author-defect-analysis (new); a defect mode in author-failing-tests and a fix mode in author-code; author-rca, author-fix-design and author-regression-test marked stale.
- Agents: test-engineer also understands the defect; code-builder gains a fix mode; tech-designer no longer lists the old fix skills.
- Settings: fix-work.test-model (sonnet), fix-work.builder-model (opus), fix-work.tries (3); gates.plays.fix-work stays off.

## Checks

- /fix-work's 42 script tests and /build-work's 51 pass.
- build-play's linter: 0 gaps on both plays.
- The component linter shows the same 36 errors as main; none is in this change.

Note: /refactor-work (stale, not installed) still names author-regression-test as a tech-designer skill; its rebuild will move it to author-failing-tests.

Closes #1076

## Self-review

# Self-review for #1076 (rebuild of /fix-work for BI-3, "Fix defects test first")

Branch `feature/1076-fix-work`, compared as `origin/main...HEAD` (8 commits, 44 files).
Rules: the base self-review rules (`.phoenix/core/memory/standards/rules/self-review.md`, no project override).
Scope: issue #1076 and the approved design in `.garura/project/issues/1076/specs/design.md`
(rebuild; position both, the play runs the end sequence; the "agree the fix" stop off by default).
Informational only; the approve or reject gate is validate-work.

Verdict: no findings that must stop the merge. no P1, 1 P2, 3 P3, 2 P4 (counts below).

## Scope checks

- [PASS] Matches the issue. The play, its ICE and stop condition, the three skills (one new, two with a new
  mode), the two agents and the config block are all what the design lists. Evidence: design.md "The steps" and
  "What it reuses" against the file list.
- [PASS] Design choices followed. `position: both` in `core/components/plays/fix-work/SKILL.md`; steps 9 to 12 run
  commit-work, review-work, validate-work and merge-work as sub-plays, the merge keeping its pinned stop. The agree
  stop reads `gates.plays.fix-work`, which is `off` in `core/config.yaml` (line 222), so it is off by default and
  `--skip-arg` can skip it with a record.
- [PASS] Rebuilt, not patched. The old design-with-alternatives path is gone; author-rca, author-fix-design and
  author-regression-test are only marked `stale: true` with a note, not edited.
- [PASS] No scope creep. The only other files are 10 STM records under `.garura/project/issues/1076/`, the usual
  evidence of this run.
- [P4] Size is large (4211 added lines), but most of it is the play's scripts with a 42-test suite, the play and its ICE, and one new skill. Reviewable in sections; no split needed.
- [PASS] No stray artifacts. No `__pycache__` or `.pyc` is tracked; no debug prints beyond the scripts' JSON
  result lines, which are their output. The one untracked file, `.garura/project/issues/1076/context/resolved-rules.json`,
  is this review's own input.
- [P4] The design names the shared helper `build_work_common.py`; the code copies it as `fix_work_common.py`. The
  name differs, the job is the same, and the play's own metadata lists the right name. No action needed.

## Quality checks

- [PASS] Tests present. `core/components/plays/fix-work/scripts/test_fix_work.py` has 42 tests; run here with
  `python3 -m unittest test_fix_work`: 42 ran, all OK.
- [PASS] Lint. `core/tools/lint-components` over `core/components`, run from the repo root with the dependencies
  of the main checkout, reports 37 violations in total, none in any file this change touches.
- [PASS] Commits are clean. All 8 commits use conventional types (feat, chore, docs) and carry `(#1076)`.
- [PASS] No secrets and no personal details. The diff has no keys, tokens, home-folder paths or account names.
- [PASS] The intent guarantees are enforced by scripts, not by the builder's word. The builder gets only its part
  (`check_builder_inputs.py` before every dispatch), tests are shown failing first (`run_check.py`, `check_tests.py`),
  a defect no feature covers stops as a new need (`check_understanding.py`; the other checks accept that outcome and
  the stop condition D1 to D5 still holds), and nothing in the model, plans or issue may change (`check_scope.py`).
- [P2] A play on main still depends on a skill this change retires from its agent. `refactor-work/SKILL.md` (lines
  50, 146, 467) lists `author-regression-test` as a skill of `tech-designer`, but this change removes that skill's
  row from `core/components/agents/tech-designer.md` and marks the skill `stale`. The skill file still exists, so
  nothing breaks today, but refactor-work's characterization tests lose their documented route and a later clean-up
  of stale skills would break it. Fix: keep the row for `author-regression-test` in tech-designer with a note that
  refactor-work uses it, or move refactor-work to `author-failing-tests` in its own change.
- [P3] Docs not in step. `docs/components/agents.md` (lines 155 to 157) and `docs/components/skills.md` (line 41)
  still say author-rca, author-fix-design and author-regression-test are fix-work's skills, and nothing lists the
  new `author-defect-analysis`. Fix: update both pages in this change or a docs commit.
- [P3] `CHANGELOG.md` still names the old `fix-it` play and has no line for the rebuilt `/fix-work`. Add one line
  under the next release if the project keeps the changelog current.
- [P3] `core/components/plays/fix-work/SKILL.md` line 240 says "(REC10)" while its own recovery table is keyed by
  failure condition (F10). REC10 exists only in `reference/ice.md`. Change it to "(F10)" with a direct edit; it is
  not an intent change.
- [PASS] Nothing obviously broken. Every script the play names exists in its scripts folder; the new-need path
  keeps the stop condition satisfiable; the agree stop, the tries bound and the understand-again loop each have a
  record file the stop condition or a step check reads.

## Counts by severity

| Severity | Count |
|----------|-------|
| P1 (must not merge) | 0 |
| P2 | 1 |
| P3 | 3 |
| P4 | 2 |

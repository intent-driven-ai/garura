## What this changes

Carries out ADR 071 (merged in #1080): the /refactor-work play is dropped, because refactoring is the tidy step inside /build-work and /fix-work.

- Deletes core/components/plays/refactor-work/.
- Deletes the five skills that lost their last caller, as the product owner decided when accepting the ADR: derive-blast-radius, scan-test-harness, scan-test-surface, check-generated-tests, author-regression-test.
- Removes the play's gate switch from core/config.yaml, its Next-map entry, and its place in the position list.
- Maps the removed names to null in rename-map.yaml (refactor, refactor-code, refactor-work, the five skills and their own old names), as ADR 059 did, so the old-name check still reports them.
- Updates the naming example (scan-test-surface → find-model-gaps), the glossary, play-patterns' evidence, and the component docs. The `refactor` verb row in docs/components/plays.md stays, as ADR 071 keeps the verb.

## Checks

- The component linter shows the same 36 errors as main; none is new or in a changed file.
- build-play's play linter passes on /build-work and /fix-work, and both plays' tests pass.
- No live reference to the deleted names remains outside the ADRs, the rename map and two stale skills.

The model pages that still cite the deleted parts are fixed separately in #1079 (now listing every page found).

Closes #1078

## Self-review

# Self-review: #1078 (delete /refactor-work and its five skills, per ADR 071)

Range: origin/main...HEAD (6 commits). Rules: standards/rules/self-review.md (base, not overridden).
Scope of this change: ADR 071 Decision 1 and Decision 4, and nothing else.

## Summary

- P1: 0
- P2: 0
- P3: 2
- P4: 4

Blocking: none.

## Scope checks

- [PASS] Matches the issue. The play folder `core/components/plays/refactor-work/` (SKILL.md, reference/ice.md, six scripts, stop-condition.yaml) is gone, and so are the five skills `derive-blast-radius`, `scan-test-harness`, `scan-test-surface`, `check-generated-tests` and `author-regression-test`.
- [PASS] Gate switch removed from `core/config.yaml` (one line). Next-map entry removed from `pipeline-next.md`. Play removed from the position list in `pipeline-position.md`.
- [PASS] `rename-map.yaml`: `refactor`, `refactor-code` and `refactor-work` map to `null`. The five skill names map to `null`, and so do their four old names (`compute-blast-radius`, `detect-test-harness`, `map-test-surface`, `run-generated-tests-isolated`), which used to point at skills that no longer exist.
- [PASS] Docs rows removed in `docs/components/agents.md`, `docs/components/skills.md` and `docs/philosophy/garura-reference-implementation.md`. The `refactor` verb row in `docs/components/plays.md` (line 360) is untouched, as the ADR says it must stay.
- [PASS] No live reference to the deleted names outside the allowed places. The grep for all eleven names (the play, `refactor-code`, the five skills, the four old skill names) over the tree, minus `docs/adr/`, `.garura/project/` and the product model, finds only: `rename-map.yaml` (the null mappings), the stale `author-rca` and `author-fix-design` skills, `glossary.md` and `play-patterns.md` (both now say dropped or deleted, ADR 071), `docs/philosophy/garura-reference-implementation.md` line 289 (says "since deleted, ADR 071"), and the installed copy `.garura/core/config.yaml` line 209 (left alone on purpose; it changes on the next install).
- [PASS] No installer or script references them: `installer/` (only `install.sh`), `core/tools/` and `core/components/plays/install-garura/` hold none of the names.
- [PASS] YAML parses: `core/config.yaml`, `rename-map.yaml` and the two new run records `analysis.yaml` and `commits.yaml` all load.
- [PASS] Nothing else changed. The other files in the range are the run's records under `.garura/project/issues/1078/context/`.
- [PASS] Reasonable size. 32 files, almost all deletions; the 174 added lines are the null mappings, the reworded docs lines and the run records.
- [PASS] No stray artifacts left behind in the source.

## Quality checks

- [PASS] Component linter (`core/tools/lint-components`, run from the repo root): 36 errors and 1 warning, all of the kinds missing-section, missing-frontmatter-field and missing-standard-play-close, none on a file this change touches. They are older than this change.
- [PASS] Tests: none needed. The change deletes a play and edits rule and doc files; no behaviour is added.
- [PASS] Commits: conventional format, each references #1078, no Claude attribution trailer.
- [PASS] No secrets, no personal name or home path in any added line of the diff.
- [PASS] Docs in step: the three component docs, the glossary and the rule files were updated with the deletion.

## Findings

- P3: The product model still cites the deleted play and skills in more pages than ADR 071 lists. The ADR names five pages under `build-work-test-first/` and `fix-defects-test-first/`. The grep also finds `fn-write-failing-tests/feature.md` and `fn-write-defect-tests/feature.md` (cite `author-regression-test`), `settings/capability.md` and `settings/fn-checkpoint-settings/feature.md` (cite the play), and `features/fn-744/feature.md` (history, can stay). The separate model-pages issue the ADR creates should list all of them.
- P3: `.garura/product/product-os/features/fn-746/feature.md` (lines 30 and 49) quotes `naming.md` lines 52-56: "`scan-test-surface`, not `scan-test-surface-from-code`". This change reworded that example in `naming.md` to `find-model-gaps`, so the quote no longer matches the rule file. Decision 4 does not name `naming.md` for this edit. The edit is right (the old example named a deleted skill), but fn-746 needs the same fix in the model-pages change.
- P4: `docs/components/skills.md` "Defect resolution" row now reads `author-defect-analysis` (the stale `author-rca` and `author-fix-design` remain). The skill exists, but the row gained a name rather than only losing `author-regression-test`. Accurate, slightly more than a pure removal.
- P4: `docs/philosophy/garura-reference-implementation.md` line 289 still describes the build agent calling `scan-test-harness`. ADR 071 says `/build-work` was rebuilt in #1074 without it, so the sentence was already wrong before this change; "(since deleted, ADR 071)" is a patch. The same section says the `/build-work` gate is off while `core/config.yaml` has it on. Both predate this change.
- P4: `play-patterns.md` line 17 still says "The refactor play (garura:refactor, issue #341) established this pattern." Line 24 now says the play was dropped, so the pair reads as history. Fine as is.
- P4: `assess-pr` was not run as a separate skill call; its checks (scope, size, commits, secrets, docs, stale references) were applied by hand against the range above, with the rules file as the standard.

## Result

Raise is safe. No P1.

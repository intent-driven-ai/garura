## What this changes

Records ADR 071, accepted by the product owner on 2026-12-11: the /refactor-work play is dropped. Refactoring is the tidy step inside /build-work (#1074) and /fix-work (#1076), each followed by a check that every test still passes. BI-3 has no refactor capability, and a play whose job is gone is dropped with an ADR, as ADR 051 did for /next. A standalone tidy of existing code, if it is ever wanted, starts as a capability through /specify-capabilities.

The product owner's two picks, written into the ADR:
- The five skills that lose their last caller (derive-blast-radius, scan-test-harness, scan-test-surface, check-generated-tests, author-regression-test) are deleted with the play, in the same #1078 change.
- BI-3's model pages that still name /refactor-code are corrected separately: #1079.

This PR holds the ADR and the index only. The play and the five skills are deleted in a second change under #1078, after this one merges, as the ADR says.

Two wording points from the self-review are handled in that second change: the rename-map entries are changed to map to null there (the ADR's affects line reads as if they already do), and docs/components/plays.md line 360 is the refactor verb row, which stays.

Refs #1078

## Self-review

# Self-review: #1078 (record ADR 071, dropping the /refactor-work play)

Range: origin/main...HEAD. Rules: standards/rules/self-review.md (base, not overridden).
Scope of this change: the ADR only. The play's deletion is a later change under the same issue, by the ADR's own decision (Decision 1), so its absence is not a finding.

## Summary

- P1: 0
- P2: 0
- P3: 2
- P4: 1

Blocking: none.

## Scope checks

- [PASS] Matches the issue. The change adds `docs/adr/071-the-refactor-work-play-is-dropped-refactoring-is-the-tidy-step-of-build-work-and-fix-work.md`, one row in `docs/adr/_index.md`, and the run's records under `.garura/project/issues/_adr/20261211-170240/` and `.garura/project/issues/1078/context/`.
- [PASS] No scope creep. No file under `core/`, `docs/components/` or the product model is touched.
- [PASS] Reasonable size. One ADR of 105 lines plus the run records (the large files are copies of the ontology and ADR template put in short-term memory).
- [PASS] No stray artifacts. The records are the design-adr run's own evidence.

## Quality checks

- [PASS] ADR lint: `adr.py lint` returns valid, no problems.
- [PASS] Business-intent guard: `adr-check.json` shows declared `none` matches the guard (no intent touched).
- [PASS] Index row reads Accepted, dated 2026-12-11, number and link match the file name.
- [PASS] Every Affects path exists on this branch (play folder, `core/config.yaml`, the four rules files, the five skills, `docs/components/plays.md`, `docs/philosophy/garura-reference-implementation.md`, `naming.md`, `naming.yaml`, the two BI-3 capability pages, ADRs 023, 051, 053, 059, 066).
- [PASS] Spot-checked line cites: `core/config.yaml` 224, `pipeline-next.md` 68 and 70, `pipeline-position.md` 12, `rename-map.yaml` 22 and 56, `play-patterns.md` 24-26, `docs/philosophy/garura-reference-implementation.md` 108, and the BI-3 capability lines 9, 33, 92 (build) and 10 (fix) say what the ADR states.
- [PASS] No personal name or home path in any added line of the diff (grep for the user's names and `/Users/` is empty).
- [PASS] Commits: conventional format, each references #1078, no Claude attribution trailer.
- [PASS] No secrets.

## Findings

- P3: Affects line says `rename-map.yaml` lines 22 and 56 "map to `null`". Today they map to `refactor-work`; Decision 4 makes them `null`. A reader of the Affects line may think they already do. Say "are changed to map to `null`".
- P3: Affects and Decision 4 say rows and lines naming the play leave `docs/components/plays.md` (line 360). Line 360 is the `refactor` verb row of the verbs table, which Decision keeps ("The verb refactor stays"). The deletion change must not remove it. Name the lines that name the play (check for a `/refactor-work` mention there) or say the verb row stays.
- P4: The ADR states "Accepted" while its text speaks of "after this ADR is accepted and merged". Harmless; the wording reads as after the merge of this change.

## Result

Raise is safe. No P1.

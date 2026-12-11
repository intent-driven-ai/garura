Harness verdict (gate off per gates.plays.validate-work): approve

No P1 finding. The deletion matches ADR 071: the play and the five skills are gone, nothing live names them, the install still works without them, both remaining BI-3 plays' tests pass (51 and 42), and the component linter shows no violation in a changed file (37 were there before).

Disputed (kept on purpose):
- P2 F-1: docs/components/plays.md line 360 is still there. It is the `refactor` verb row, which ADR 071 keeps (its third point for the person who accepts it); the ADR's Affects entry that names it is the wording error recorded as A-1 on PR #1080.

Left for later (not blocking):
- P3 F-2: the "dropped/deleted, ADR 071" notes in the glossary and play-patterns.md add hits to the old-name check, which cannot tell a note from a live use.
- P3 F-3: the stale author-rca and author-fix-design skills still name the deleted author-regression-test.
- P4 F-4, M2: the ADR 071 entries in rename-map.yaml sit between the ADR 059 comment and its entries.
- P4 F-5: garura-reference-implementation.md line 289 still describes the old /build-work.
- P4 F-6: the installed .garura/core/config.yaml keeps `refactor-work: off` until the next install.
- P4 M1: ADR 071's Affects list does not name the extra null entries in rename-map.yaml.
- P4 M3: play-patterns.md still says the refactor play established the pattern.
- P4 M4: the new naming example (find-model-gaps) shows the rule less sharply than the old one.

The model pages that cite the deleted parts are tracked in #1079. Findings with their basis: .garura/project/issues/1078/review/findings.yaml.

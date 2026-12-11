Harness verdict (gate off per gates.plays.validate-work): approve

No P1 or P2 finding. ADR 071 passes the template lint, every path in its Affects list exists, and the index has a row for every ADR (71 Accepted, 2026-12-11). No category in this change is design-bearing (the ADR playbook rules design-grounding out).

Left for later (not blocking):
- P3 A-1: the Affects line lists docs/components/plays.md line 360, but that is the refactor verb row, which the ADR keeps; the deletion change under #1078 leaves it in place.
- P4 A-2: the five-skills point says the decision does nothing to the skills, while its decision line and Decision 4 delete them in #1078.

Findings with their basis: .garura/project/issues/1078/review/findings.yaml.

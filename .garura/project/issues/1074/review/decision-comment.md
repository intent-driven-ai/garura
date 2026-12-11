Harness verdict (gate off per gates.plays.validate-work): approve

No P1 or P2 finding. The play's 51 script tests pass, build-play's play linter shows 0 gaps, the standards scan found nothing, and the component linter shows no violation in a changed file (37 were there before).

Left for later (not blocking):
- P3 H-3: docs/components/agents.md still describes the old test-engineer (Opus, four skills).
- P3 H-1: the design stop and the departure/escalation stops in /build-work do not declare a risk class inline; the two Step 8 stops have no config switch.
- P3 H-2: derive-blast-radius and author-baseline-tests are now called by no agent or play; scan-test-surface still says "used by test-engineer".
- P3 M1: pipeline-next.md mixes "epic" and "plan item" in the execute-loop entries.
- P3 M2: the /validate-slice → /validate-uat chain is described as waiting for its rebuild but is not marked stale in the map.
- P4 H-4: design_gate.py re-implements gate resolution and has no pinned or conditional path of its own.
- P4 H-5: author-code and author-failing-tests pin a model in their frontmatter as well as the play's settings.
- P4 H-6: no step eval ties the test run to the test-model setting (only the test writer).
- P4 M3: pipeline-next.md names "BI-4, BI-5" without saying what they are.

Each finding, with its basis, is in .garura/project/issues/1074/review/findings.yaml.

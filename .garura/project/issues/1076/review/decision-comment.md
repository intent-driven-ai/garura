Harness verdict (gate off per gates.plays.validate-work): approve

No P1 finding. The play's 42 script tests pass, build-play's play linter shows 0 gaps, the standards scan found nothing, and the component linter shows no violation in a changed file (37 were there before).

Left for later (not blocking):
- P2 DG-1: when the tries run out and the defect goes back to be understood again, nothing hides the builder's edits from the test writer, so the test writer can read the builder's code. BI-3's "write the tests that prove the defect" page says it never reads the builder's code.
- P3 DG-2: the plain-words check rests on a file the test-engineer writes about its own output; no script reads it.
- P3 DG-3: a builder's read of a test is only flagged, while BI-3's fix-code page lists a read as a failure. The same holds for /build-work.
- P3 Q-OBS-1: run_check.py deletes the old report at a path read from harness.json without checking it stays inside the project (the same code is in /build-work).
- P4 DG-4: Step 6 cites REC10, which exists only in the ICE; the play's table uses F10.
- P4 DG-5: Step 3 declares no checkpoint class (it resolves to standard).
- P4 DG-6: author-rca, author-fix-design and author-regression-test are kept as stale; their only caller is gone.

Each finding, with its basis, is in .garura/project/issues/1076/review/findings.yaml.

# Tasks: Garura lite (#1084)

Source spec: tasks/plan.md

- [x] 1 ADRs (072-077, proposed): lite only and the heavy version removed; the 11 command names; commands as hand-written skills with ice.md and a check (no compiler); the IDSD v4 model; memory renamed to context; engineering practice kept as context pages in Garura's own words
- [x] 2 Remove the heavy version: every play, loop, skill, agent and tool the 11 do not use, and the compiler plays
- [x] 2b Clean the tracker (97 deleted, 48 closed as not planned, 39 kept; archive at ../archive/issues-2026-12-12 outside the repo): archive, then delete the open issues of removed parts (garura and garura-intents); link the kept ones to #1084; close unclear ones as not planned and list them
- [x] 3 Shared base: command standard, check-command tool, engineering context, persona agents, settings, run records
- [x] Checkpoint 1: installer 79, context tool 143, linter 7 files and checker 12 tests pass; core/ names no removed part outside test examples and the glossary (docs, task 15); 9 lint errors left in kept skills, fixed with their commands
- [x] 4 specify-product (built; bake-off pending)
- [x] 5 design-ux (built; bake-off pending)
- [x] 6 design-tech (built; bake-off pending)
- [ ] Checkpoint 2: blind judging against the reference set on both briefs
- [ ] 7 shape-work
- [ ] 8 build-work
- [ ] 9 fix-work
- [ ] Checkpoint 3: hidden tests and planted bugs against the reference set
- [ ] 10 review-work
- [ ] 11 merge-work
- [ ] 12 validate-work
- [ ] Checkpoint 4: planted defects against the reference set's review commands
- [ ] 13 learn-work
- [ ] 14 view-work
- [x] 15 Installer and docs
- [ ] 16 End-to-end bake-off against the reference set
- [ ] 17 PR and merge to main
- [x] owed: track-issue still expects template-manager's issue template and may not set the Bug type (done: track-issue runs _shared/tracker.py, which sets the type where the tracker has types and adds it as a label where it has none)
- [x] owed: one shared tracker client in commands/_shared/ (shape-work's resolve_issue.py writes its own gh/glab calls since platform_adapter.py left with the plays); fix-work's floor guard and build-work's floor_guard.py to merge into one shared script (done: commands/_shared/tracker.py and floor_guard.py; shape-work, fix-work, build-work, review-work, validate-work and the open-pr skill use them)
- [x] owed (done): context/standards/templates/pr-body.md still describes the old checklist-and-eval body (review-work builds the body in pr_body.py); lint installed-paths.js still lists assess-pr/reference/quality-rules.md

## Next session (paused 2026-12-12 at 50% usage; the day's stop is 55%)
- [ ] shape-work, view-work and the other tracker users work with no tracker: a local issue number and the tasks files only (lite runs with or without a tracker)
- [ ] CONSTRAINTS.md names Garura's floor guard by the command that runs it, not as a file "already here"
- [ ] checkpoint 2 rerun with /shape-work in the commands arm (both briefs), judged against the reference set and the draft
- [ ] checkpoint 3 build rerun with the cost fixes (11d63c66): hidden tests, cost, time
- [ ] checkpoint 4: planted defects against /review-work and /validate-work beside the reference set's /review
- [ ] task 16: carry the build through /review-work, /merge-work, /validate-work, /learn-work
- [ ] task 17: the PR, its review, the merge to main

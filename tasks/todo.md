# Tasks: Garura lite (#1084)

Source spec: tasks/plan.md

- [x] 1 ADRs (072-077, proposed): lite only and the heavy version removed; the 11 command names; commands as hand-written skills with ice.md and a check (no compiler); the IDSD v4 model; memory renamed to context; engineering practice kept as context pages in Garura's own words
- [x] 2 Remove the heavy version: every play, loop, skill, agent and tool the 11 do not use, and the compiler plays
- [x] 2b Clean the tracker (97 deleted, 48 closed as not planned, 39 kept; archive at ../archive/issues-2026-12-12 outside the repo): archive, then delete the open issues of removed parts (garura and garura-intents); link the kept ones to #1084; close unclear ones as not planned and list them
- [x] 3 Shared base: command standard, check-command tool, engineering context, persona agents, settings, run records
- [x] Checkpoint 1: installer 79, context tool 143, linter 7 files and checker 12 tests pass; core/ names no removed part outside test examples and the glossary (docs, task 15); 9 lint errors left in kept skills, fixed with their commands
- [x] 4 specify-product
- [x] 5 design-ux
- [x] 6 design-tech
- [x] Checkpoint 2: blind judging against the reference set on both briefs
- [x] 7 shape-work
- [x] 8 build-work
- [x] 9 fix-work
- [x] Checkpoint 3: hidden tests and planted bugs against the reference set
- [x] 10 review-work
- [x] 11 merge-work
- [x] 12 validate-work
- [x] Checkpoint 4: planted defects against the reference set's review commands
- [x] 13 learn-work
- [x] 14 view-work
- [x] 15 Installer and docs
- [x] 16 End-to-end bake-off against the reference set
- [ ] 17 PR and merge to main
- [x] owed: track-issue still expects template-manager's issue template and may not set the Bug type (done: track-issue runs _shared/tracker.py, which sets the type where the tracker has types and adds it as a label where it has none)
- [x] owed: one shared tracker client in commands/_shared/ (shape-work's resolve_issue.py writes its own gh/glab calls since platform_adapter.py left with the plays); fix-work's floor guard and build-work's floor_guard.py to merge into one shared script (done: commands/_shared/tracker.py and floor_guard.py; shape-work, fix-work, build-work, review-work, validate-work and the open-pr skill use them)
- [x] owed (done): context/standards/templates/pr-body.md still describes the old checklist-and-eval body (review-work builds the body in pr_body.py); lint installed-paths.js still lists assess-pr/reference/quality-rules.md

## Added on 2026-12-13, on the product owner's word
- [x] 18 One agent gathers the practice pages into short-term context; skills read only the copies (ADR 039)
- [x] 19 fix-work fixes a review's finding on the pull request's own branch; a person can accept a finding with a reason
- [x] 20 Settings for evidence, each check, the reviewers' thinking and the screen flows; depth is their preset (ADR 078)
- [x] 21 An agent reads the documents only at deep; hidden tests and the doubt check on risky work start at standard
- [x] 22 merge-work takes finished work all the way in: what is left over, the review, one yes, the merge, the rollback plan
- [ ] 23 The shared pages go to Phoenix context, with the old state tagged

## Left for later, each on its own
- Shipping to an environment: #1098
- Not measured yet: the clinic brief and the build at deep; the second brief (tax) since the first round

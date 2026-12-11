## What this changes

/build-work is rebuilt for BI-3 (Design → Code). A technical lead runs `/build-work <id>` on any plan item. The play gathers that item and everything under it from the plan file, collects each story's context from memory, designs every story, chore and spike, and waits for the technical lead to confirm the design (the stop is on by default). A test writer on the test model (Sonnet) writes a failing test for every expectation, and a separate check shows each one fails. The builder (Opus) then writes the code from the design and its own part, never seeing a test or an eval, until the check's record shows every test passing. It tidies the code and adds the built stories to the slice's usage guide. The play does not commit; /commit-work and the end sequence follow it.

The old play built a ready epic it read from the model's index and accepted done from a steelman verdict. That job moved to the plan file (ADRs 068 to 070), so the play was rebuilt with /build-play, not patched.

## What is in it

- The play: a new ICE (15 constraints, 13 failure conditions, 10 scenarios, 6 Done means), the compiled SKILL.md, the stop condition, 12 new scripts with 51 tests, and the old scripts removed.
- Four new skills: author-work-design, author-failing-tests, author-code, author-usage-guide.
- Agents: test-engineer rewritten for the test writer's job (no longer stale); tech-designer and code-builder gain a /build-work section.
- Settings: the design stop is on; new build-work settings (test model, builder model, tries, sample code, screen design, design style); the old implement settings are removed. The Next line after /build-work is now /commit-work.

## Checks

- The play's 51 script tests pass.
- build-play's linter: 0 gaps.
- The component linter shows the same 36 errors as main; none is in this change.

Not done yet: a run of /build-work on a real plan item in a scratch project, the last "Done when" line of the issue.

Refs #1074

## Self-review

# Self-review: #1074 (rebuild /build-work: design, failing tests, then a build that never sees the tests)

Branch: feature/1074-rebuild-build-work, diff origin/main...HEAD (8 commits, 54 files).
Rules: the base self-review rules, resolved from Phoenix memory (no project override).
Scope read against the issue's GitHub text and the approved design records in `.garura/project/issues/1074/specs/` (intent-draft.md, parts.md, run-layout.md).

Blocking: none. No P1 findings. This list informs the PR; it is not the approve or reject gate.

Findings by severity: 0 at P1, 2 at P2, 2 at P3, 2 at P4.

## Scope checks

- [PASS] Matches the issue. The diff holds the rebuilt play (`core/components/plays/build-work/`), its four new skills (`author-work-design`, `author-failing-tests`, `author-code`, `author-usage-guide`), the three changed agents (`test-engineer`, `tech-designer`, `code-builder`), the new settings in `core/config.yaml`, and the Next-map line in `core/components/memory/standards/rules/pipeline-next.md`. All of it maps to the issue's steps and its "what happens to the old play" list.
- [PASS] No scope creep. Dropped old scripts (`check_ready_epic.py`, `update_epic_status.py`, `render_plan.py`, `validate_plan.py` and others) are the ones the issue says to drop. The only outside-the-play edits are the config, the Next map and the agents, all named in the issue or the parts list.
- [P4] Size. About 5,200 lines added and 3,000 removed, mostly the play's SKILL.md, its ICE, 14 check scripts and a 774-line test file. It cannot be reviewed in one sitting, but it is one rebuilt play and the split by commit (play, skills, agents, config) makes it reviewable in four reads. No action needed; say so in the PR.
- [P4] The diff carries the issue's own STM files (`.garura/project/issues/1074/context/*`, `specs/*`). They are the design record and run records, committed on purpose. Two "record commit-work run artifacts" commits are noise but harmless.
- [PASS] No stray artifacts. `__pycache__` is ignored by `.gitignore` and not tracked. No debug prints, commented-out blocks or scratch files found.

## Quality checks

- [P2] The GitHub text of #1074 no longer matches what was built. The issue says the play "ends with the work committed on its branch", gives each piece its own commit, and has the result-checker agent make the done check. The approved design (parts.md, SKILL.md C0 and C13, the F13 guard) leaves the work uncommitted, makes no commits, and makes the done check a stop condition over script records with no agent. The Next map was changed to match the design (`/commit-work` follows). The issue should be brought in step with the design, so a reader of the issue is not told something the play does not do. Also decide whether "one commit per piece, so any piece can be undone" is dropped on purpose; the design records show it dropped, the issue still lists it as a practice brought in.
- [P2] The issue's "Done when" is not shown yet. Nothing in the diff or the issue shows (a) the /build-play lint passing, (b) the step evals and scenario evals passing (there is no evals folder in the play's diff), or (c) a run in a scratch project that builds one small item end to end. I could not run the component lint here: it stops on a missing `js-yaml` module in this worktree. The 51 script tests do pass here (`python3 -m unittest test_build_work`, 51 tests, OK). The lint, the evals and the scratch run are owed before the issue can be called done.
- [PASS] Tests present. `scripts/test_build_work.py` has 51 tests over the play's scripts, with fixtures for plan files, issues and a spine, including real-shaped plan files (788, 900).
- [PASS] Commits are clean. Eight conventional commits, each naming #1074. No Claude attribution lines in any commit message.
- [PASS] No secrets. A search of the added lines for keys, tokens, passwords, home-folder paths and personal names found nothing.
- [P3] Docs not in step. `docs/components/agents.md` still describes the old test-engineer (opus; "blast radius computation, verification scenario authoring") and the old implement-play sub-role text, and `core/components/memory/standards/rules/pipeline-next.md`'s own other lines still say "per epic" for the later plays. The agent's front matter now says sonnet and one job (writing the failing tests). The agents doc should say the same.
- [P3] The test-model rule is enforced only in the play's own instructions. The play's pre-flight table says it halts when `build-work.test-model` and `build-work.builder-model` are missing or equal, but no script in `scripts/` checks it, so the halt rests on the orchestrating model following the text. A small check in the pre-flight would make the guarantee mechanical, as the other guarantees are.
- [PASS] Nothing obviously broken. No leftover TODO or FIXME in the added lines; the old `implement:` config block was removed and no code reads it any more.

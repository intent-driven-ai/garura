# Self-review: #1082 (rebuild /design-architecture and /design-surface for BI-2)

Branch: feature/1082-rebuild-design-plays, range origin/main...HEAD (8 commits, 75 files).
Rules: the resolved self-review rules (`.phoenix/core/memory/standards/rules/self-review.md`, base copy, no project override).
Informational only. It is not the approve or reject gate.

## Summary

The change does what the issue asks: both plays now set or update the whole project's positions once, each choice is confirmed by a person, and every update is a new version under `.garura/product/arch/` or `.garura/product/ux/` that keeps the old one. All four BI-2 feature ICE are carried by the two plays' ICE, and every Fails-if is enforced by a script or a named step, with two gaps noted below.

Counts: P1: 0 (none). P2: 1. P3: 3. P4: 1.
Blocking issues: none.

## Scope checks

- Matches the issue: PASS. The two plays are rebuilt together, plus the two new author skills, the tech-designer section, and the pipeline position and next-step rules for the two plays. Nothing else moved.
- No scope creep: PASS. Files outside the two plays are `core/components/agents/tech-designer.md`, `core/components/skills/author-project-architecture/SKILL.md`, `core/components/skills/author-project-surfaces/SKILL.md`, and two rules files under `core/components/memory/standards/rules/` (`pipeline-next.md`, `pipeline-position.md`). Each one is needed by the rebuilt plays. The rest is the run's records under `.garura/project/issues/1082/`.
- Reasonable size: PASS with a note (P4-1). +5653 / -9096 lines, mostly the old slice-era scripts removed.
- No stray artifacts: PASS. No `__pycache__` tracked, no debug prints, no home path or account name in the added lines.

## Quality checks

- Tests present: PASS. 47 tests in each play's `test_design_plays.py`, all passing, including a test that both script sets are identical.
- Commits are clean: PASS. 8 commits, conventional format, each names #1082, no attribution trailer.
- No secrets: PASS. Scan of added lines found no key, token or credential.
- Docs in step: PASS. Pipeline rules and the agent definition are updated. See P3-3 for older references.
- Nothing obviously broken: PASS with the notes below.

## Checks run

- Play ICE against compiled play: `reference/ice.md` fingerprints in both SKILL.md files match the files (design-architecture 0f45eeac..., design-surface ebdab4c9...). Both ICE carry one failure condition F1-F9 and one recovery for each.
- BI-2 feature ICE (fn-set-architecture 5 Fails-if, fn-update-architecture 4, fn-declare-surfaces 3, fn-update-surfaces 3) against the plays:
  - No choice without memory or an approved update: enforced by `check_proposal.py` (memory source must be a gathered learning and line range; an update must be one this run raised and a person approved).
  - No choice without a person's confirmation: enforced by `record_confirmation.py` and `check_version_file.py`.
  - Contradicting the project's code: judged by tech-designer only (P3-1).
  - Two parts with one job, seam that says nothing crosses it: enforced by `check_proposal.py`.
  - Work stops for a missing choice: enforced by gaps that hold no answer and by the play never waiting.
  - Updates in place, lost old version, two answers in force: enforced by `check_versions.py` and `write_version.py` (refuses to overwrite).
  - A slice-level surface or a guideline serving nothing: enforced by `check_proposal.py`.
  - An agent designing a slice cannot find the properties and guidelines: not enforced (P2-1).
- Script sets identical: PASS. `diff` of the two `scripts/` folders shows no difference except untracked `__pycache__`.
- Tests: `python3 -m unittest discover -s core/components/plays/design-architecture/scripts -p "test_*.py"` 47 OK. design-surface 47 OK. /build-work 51 OK. /fix-work 42 OK.
- Linter: not run. `node core/tools/lint-components/index.js --target core/components` stops with "Cannot find module 'js-yaml'" in this worktree (P3-2).

## Findings

### P2

- P2-1. The Fails-if "an agent that designs a slice on a declared surface cannot find its properties and guidelines, and decides them alone with no gap named" (fn-declare-surfaces) has no failure condition in `core/components/plays/design-surface/reference/ice.md`, no recovery and no check. The Done means line (an agent designs a slice from the declaration alone) is also not measured. Nothing in the repo tells a design play to read `.garura/product/ux/_current.yaml`. Fix through the ICE and /fix-play: add the failure condition, and either a check that `_current.yaml` points to the version in force or a pointer in the plays that design on a surface.

### P3

- P3-1. "A choice contradicts what the project's code already uses" (F4/C5 of design-architecture) is judged only by tech-designer; `check_proposal.py` says so in its header. SE-3 in SKILL.md reads like a script check. State in SE-3 that it is the agent's judgment, so no one assumes a script holds it.
- P3-2. The linter did not run here, so the lint rules (installed paths, naming, anchor pair for the Standard Play Close) are unverified for these two plays. Run it where `js-yaml` is installed before merge.
- P3-3. Older parts still describe the retired lens plays: `core/components/skills/author-ux-lens/SKILL.md`, `core/components/skills/author-architecture-lens/SKILL.md`, `core/components/memory/standards/schemas/product-os/lens/ux.yaml`, the lens grounding schemas, and `core/grounding/glossary.md` line 76 ("today's /design-architecture is the non-functional lens play"). Not wrong for this change's goal, but the glossary line is now untrue.
- P3-4. A guideline that serves `profile:<quality level>` is checked only for the prefix, not against the quality levels in the gathered product profile. A made-up level passes the check.

### P4

- P4-1. The change is large (75 files). It is one rebuild of two sibling plays that share one script set, so one review is reasonable; the PR text should say the old scripts were removed on purpose.

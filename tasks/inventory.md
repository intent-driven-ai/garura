# Inventory for the rewrite (#1084), read 2026-12-12

What the 11 commands can reuse, and what removal breaks. Line numbers are as of main d30a4725.

## Keep, rewrite under the command standard
- build-work (453 lines), fix-work (394), review-work (334), merge-work (326), validate-work (504):
  compiled plays wired to plan files (`core/tools/plan`), start-work, the Next-line map
  (template-manager), evidence close and `plays/_shared/play-close.md`. Rewrite each as a command;
  carry only the useful scripts:
  - merge-work: `merge_pr.py`, `resolve_target.py` (drop plan-branch logic), `test_merge_pr.py`
  - review-work: `submit_pr.py`
  - validate-work: `fetch_pr_context.py`, `test_fetch_pr_context.py`
  - all: `platform_adapter.py`, `preflight.py`, `session_stamp.py`, `check_stop_condition.py`
    (stamped copies; their main copies live in `plays/build-play/references/`)
- Skills worth keeping: platform-adapter (148), track-issue (165), open-pr (81), merge-pr (112),
  commit-files (81), cut-branch (113, drop plan-branch text), check-pr-quality (176), author-decision
  (89 + adr.py 506, Markdown ADR only), assess-pr, author-failing-tests, author-code.
- Tools: memory -> context (memory.py 551, pull.py, updates.py, citations.py, GUIDE.md; tests:
  `python3 test_memory.py`, `test_pull.py`, `contract/test_check_contract.py`), lint-components.

## Remove
- Plays: everything not in the 11, including start-work and commit-work (folded into shape-work and
  build-work), the compiler plays (build-play, fix-play, build-loop, fix-loop), specify-ontology.
  install-garura and uninstall-garura stay as admin tools.
- Loops: all. Tools: plan, rebuild-eval, lint-play, play-reviewer, naming (check each before).
- Skills and agents nothing in the 11 uses.

## Breaks to handle
- lint-components `shared-scripts.js:10-14` keys main copies on `plays/build-play/references/`;
  deleting build-play makes the drift check skip silently. Rewrite the rule for commands.
- Lint rules that assume compiled plays: missing-section (Compiled From, Role, Pre-flight), the
  Standard Play Close anchors, loops, direct-model-write, intent.yaml ICE checks, cross-reference
  of SCE ids, lint-play. Replace with command-standard rules.
- Installer `install.py`: META_PLAYS (:214), META_SKILLS (:218), SCOPES["harness"] (:220-304),
  `retire_renamed` reads `rename-map.yaml`; `tools_system.py:47` NOT_LAID; `memory_system.py`
  paths (TOOL_DEST :46, GUIDE_CLAUDE :51); `installer/install.sh` (:216, :324-351, :375, :474).
  `install-garura/project-instructions.md` has a "How plays run" section.
- Memory -> context rename touches: the tool (memory.py 32 hits), installer (memory_system.py 22,
  install.py 13, test_install.py 50), lint (memory-reading.js, installed-paths.js and tests),
  `agents/_shared/memory-reading.md` and `copy_memory.py`, docs (CLAUDE.md:103-104, glossary:39,
  docs/components/memory.md, rules/resolution.md, harness-standard.md). ADRs stay as history.
- Tests: plain unittest scripts, run as `python3 <file>`; lint tests `node test/<file>.test.js`
  (needs `npm install` in core/tools/lint-components). Only CI is release.yml. `.githooks/pre-push`
  blocks pushes to main except `chore(stm):` commits.
- Docs to rewrite: README.md (330), AGENTS.md (161), CLAUDE.md (180), glossary (170),
  `.garura/user-provided/managing-work.md` (310), docs/components/*, docs/framework/*,
  docs/design/playbook-catalog.md, docs/standards/harness-standard.md, docs/usage/*,
  docs/philosophy/* (9 files).
- Context rules to trim: direct-model-write, loop-contract, pipeline-position, pipeline-next,
  evidence-recording, gate-config, work-plan, expectation-generation, eval-format, surface-contract,
  grounding-eval, play-patterns; templates plan-update, plan-view, evidence-file, checkpoint,
  approval-prompt, eval-plan, work-plan; schemas/product-os. Keep pr, commits, git, self-review,
  builder-isolation, concurrent-fanout, knowledge/review.

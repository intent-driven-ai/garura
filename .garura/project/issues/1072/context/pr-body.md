Closes #1072 (turn on git worktrees for start-work in garura config).

`/start-work` now opens each new issue's branch in its own folder beside garura, named `garura-<branch>`, instead of switching the one garura folder to the new branch. That lets a person keep several garura branches open at once, each in its own Claude session.

The change is one setting, `start-work.worktree`, turned from `false` to `true` in the source config (`core/config.yaml`). Garura was reinstalled so the installed copy (`.garura/core/config.yaml`) reads `true` too. The reinstall also updated the Phoenix memory version recorded in the install manifest. The rest of the diff is the run records of `/start-work` and `/commit-work` for #1072.

Known limits, left for later and named in #1072: resuming a branch that already exists still switches the main garura folder, and an issue in a plan still switches the main folder to the plan's branch before it makes the worktree.

---

## Self-review

# Self-review: #1072 (turn on git worktrees for /start-work in garura's config)

Branch: feature/1072-start-work-worktree-on, landing on main.
Rules used: the base self-review rules (no project override), resolved in resolved-rules.json.

## What changed and why

From now on, when someone starts work in the Garura repo with /start-work, the play sets up a separate git worktree for the new branch. Before, it cut the branch inside the main folder. The change is one setting flipped from off to on. The reason is that a worktree keeps each issue's work in its own folder, so the main folder is not switched between branches.

What is in the diff against origin/main (11 files, 79 lines added, 3 removed):

- The setting itself, in the source config and in the installed copy of the config. The installed copy was rewritten by the install-garura play, not by hand, so the two agree.
- The install manifest, where only the recorded Phoenix memory version changed (4209021c6456 to e1cd70d61775). This comes from the reinstall.
- The run records of start-work and commit-work for this issue, kept under the issue's own folder.

## Known limits (not fixed here, not blocking)

Issue #1072 names two cases this change does not fix. They are limits, not findings:

1. Resuming an existing branch still switches the main folder.
2. An issue that belongs to a plan still switches the main folder to the plan's branch first.

## Scope checks

- Matches the issue: PASS. The one real change is the worktree setting, which is what the issue asks for.
- No scope creep: PASS. The manifest edit is a side effect of the reinstall and the rest is run records for this issue.
- Reasonable size: PASS. Two lines of real change; the other lines are run records.
- No stray artifacts: PASS, with one note. No debug output or commented-out code. The file resolved-rules.json is still untracked, and a checkpoint folder under the issue's folder is untracked too. Both are run records and need committing with the others or leaving out on purpose (not blocking).

## Quality checks

- Tests present: PASS (none needed). A config value flipped; no code behavior changed. The effect shows the next time start-work runs.
- Commits are clean: PASS. Five commits, all conventional format and all naming #1072. One `feat(config)` commit holds the real change; four `chore(stm)` commits hold run records.
- No secrets: PASS. A search of the diff for token, secret, password, key patterns found nothing.
- Docs in step: PASS. The comment next to the setting still reads correctly ("set up a git worktree on start only when true"). No other doc describes the old default.
- Nothing obviously broken: PASS. A merge with origin/main produces a clean tree (no conflicts). No TODOs added.

## Blocking findings

None.

## Readiness

Ready to raise. Review required: 0 items. The two known limits above stay open under #1072.

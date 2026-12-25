# ADR 083 — Garura's Home and the Team's Code May Be Apart, and an Executor Is One Issue in One Repository

**Status:** Accepted
**Date:** 2026-12-24
**Level:** framework
**Decided by:** the product owner, who approved the design · **Decided in:** #1206 and #1207
**Affects:** `_shared/where.py` and every script that takes a folder; the layout of `.garura/`, which gains `copies/`; the `code:` block of the config; #1199, which starts executors
**Business intent check:** serves bi-37, Garura supports orchestrated ways of working across multiple repositories
**Related:** ADR 079, ADR 081, ADR 082, #1155

## Context

Garura knew one folder for its own files and for the code. A team that keeps its code in other repositories got commands that looked at, changed and checked the wrong folder, and nothing said so. With two executors at work, one was judged by what the other changed.

## Decision

1. **Home and code are two words, and one script says where each is.** `_shared/where.py` reads the `code:` block of the home's config. Commands run from the home. A folder that is not the one set stops the run with one line; nothing else is used in its place.
2. **An executor is one issue in one repository.** An issue that needs several gets one executor for each, and is done when the last has landed. The product owner's words: "if 1 issue needs multiple repos, then we spawn multiple executors, 1 per repo".
3. **Each executor has its own copy**, a git worktree of the team's clone in `.garura/copies/<issue>/<repository>/`, which git in the home ignores. The team's clone is fetched into and never switched.
4. **What is kept for each repository is a file of its own** in the issue's `evidence/code/`, with no path of a machine, so two executors never write one file.
5. **A commit or a request names an issue only by an id that means the same where it stands** (#1207). The home's record says which commits are whose.
6. **Without `code:` home and code are one folder**, as before.

## Alternatives weighed

- **A link to the home inside each worktree of the code**, so that no script changes. Lost: git refuses to commit files behind a link, a team that has its own `.claude/` clashes with it, and Garura's files stand in the team's folder.
- **The copies beside the team's clone.** Lost: a session that runs in the home may be refused writes there, and an agent's limits are paths from the home.
- **The `repositories` of the product model as the setting.** Lost: the model knows no host and no folder. The names are shared.

## Consequences

- Several executors work from one home at once, in a trial of two on 2026-12-24 with nothing refused. Claude Code needs `worktree.bgIsolation` set to `none` in the home's own settings for it, and the person trusts the home once.
- A new copy has none of the team's installed packages: the repository's `setup` line installs them, which costs time and disk for each executor.
- Work in one repository that rests on unmerged work in another waits for it.
- To take it back: remove `code:`. The records of finished work stay readable.

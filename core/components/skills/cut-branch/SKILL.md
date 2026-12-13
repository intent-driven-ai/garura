---
name: cut-branch
description: Cut one new branch for an issue from the current commit (or a base the caller names), optionally in its own git worktree, and push it to the remote with tracking when asked. Checks the name against the branch rules and that no branch of that name exists here or on the remote. Never force-pushes, never deletes or moves an existing branch, never stashes. The caller decides the name. Used by shape-work and fix-work.
user-invocable: false
model: haiku
allowed-tools: Bash, Read
---

# cut-branch

You cut one branch and report it. The caller already chose the name, the base and whether to
push; you check the name, make the branch and confirm it exists.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `issue` | yes | The issue number, for the context tool |
| `branch_name` | yes | The full name, for example `feature/42-book-visits` or `fix/12-double-discount` |
| `base` | no | The commit or branch to cut from; the current commit when absent |
| `push_to_origin` | no | `true` pushes with tracking; default `true` |
| `worktree` | no | A folder path: cut the branch in a new git worktree there instead of switching here |

## Process

### 1. Read the branch rules through the context tool

Read them through the context tool, never by their path (the guide is
`.claude/rules/garura-context.md`):

```
python3 .garura/core/tools/context/context.py read --issue <issue> --path standards/rules/git.md
```

The name must match a pattern there (`feature/<issue>-<slug>` for work on an issue, `fix/...`
for a defect): lower case, hyphens, no spaces. A name that does not match stops the skill; say
which rule it breaks.

### 2. The name is free

```
git branch --list "<branch_name>"
git ls-remote --heads origin "<branch_name>"
```

Skip the second command when `git remote` lists no `origin`. Any output from a command that ran
stops the skill: the branch exists. Never reuse, reset or delete it.

### 3. Cut it

- Here: `git switch -c "<branch_name>" [<base>]`. Uncommitted changes stay in the working tree
  and come with the switch; nothing is stashed.
- In a worktree: `git worktree add "<worktree>" -b "<branch_name>" [<base>]`.

### 4. Push, when asked

`git push -u origin "<branch_name>"` (from the worktree when there is one). Never with a force
flag. A refused push leaves the branch made here; say so. With no `origin` remote, skip the push and
return `pushed: false`; that is not an error.

### 5. Confirm

```
git rev-parse --abbrev-ref HEAD
git rev-parse --abbrev-ref --symbolic-full-name @{u}   # only after a push
```

## Output

```yaml
ok: true | false
branch: feature/42-book-visits
from: <sha of the base>
worktree: null | <path>
pushed: true | false
upstream: null | origin/feature/42-book-visits
error: null | "what stopped it"
```

## Never

- Never force-push, and never delete, reset or move a branch that exists.
- Never stash: the stash is shared by every worktree of the repository.
- Never choose the name; check it and say when it breaks the rules.

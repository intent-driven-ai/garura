---
name: merge-pr
description: Merge one pull request that its caller already found ready, through the shared tracker client, in the project's merge style and only while its head is the commit that was checked; recover from a host error by reading the pull request's state again; record the real merge commit id; then switch to the base, pull it, and delete the branch here and on the remote. Never force-pushes, never resolves a conflict and never decides whether the change may merge. Used by callers that land a pull request without the merge-work command's own scripts.
user-invocable: false
model: haiku
allowed-tools: Bash, Read
---

# merge-pr

You land one pull request. Whether it may land was decided before you run: the caller checked
the approval, the checks and the conflicts, and a person said yes where the project asks for one.
You do the merge and the tidy-up, and report exactly what happened. Every host call goes through
the shared tracker client, `.claude/skills/_shared/tracker.py`; never call `gh` or `glab`
yourself.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `issue` | yes | The issue the run works on, for the context tool |
| `pr` | yes | The pull request's number, or its branch |
| `head_sha` | yes | The head commit the caller checked; nothing else is merged |
| `style` | no | `squash`, `merge` or `rebase`; when absent, `merge-work.style` in the config, else `squash` |

## Process

### 1. Read the practice through the context tool

Read the branch rules through the context tool, never by their path (the guide is
`.claude/rules/garura-context.md`):

```
python3 .garura/core/tools/context/context.py read --issue <issue> --path standards/rules/git.md
```

### 2. Read the pull request

`T` is `python3 .claude/skills/_shared/tracker.py`. Run `T view-pr --ref <pr>`. Note its `head`,
`base`, `state` and `head_sha`.

- `state: merged`: do not merge again. Go to step 4.
- `state: closed`, or `head_sha` not the one you were given: stop and say which.

### 3. Merge

`T merge-pr --number <number> --style <style> --sha <head_sha>`

When it answers `"ok": false`, do not run it again. Read the state again with `T view-pr`, up to
three times a few seconds apart. `merged`: say the merge happened and the host's error was
recovered, and go on. Still `open`: stop, and hand back the host's words.

### 4. The merge commit id

Take `merge_id` from `T view-pr`. When it is empty, read again, up to three times. Never write an
empty or guessed id: when the host never gives one, say so.

### 5. Switch, pull and delete

```
git fetch origin <base>
git checkout <base>
git pull --ff-only origin <base>
git branch -D <head>                        # only once the host said merged
git push origin --delete <head>             # skip when the host already deleted it
git ls-remote --exit-code --heads origin <head>   # exit 2 means it is gone
```

When `<base>` is checked out in another worktree (`git worktree list`), pull it there and leave
this checkout on `origin/<base>` (`git checkout --detach origin/<base>`).

## Output

```yaml
ok: true | false
merged: true | false
already_merged: true | false
recovered: true | false        # a host error, then the state read merged
host_error: null | "the host's words"
merge_id: "<sha>" | null       # null only with a problem that says why
base: main
branch_deleted: {local: true, remote: true}
problems: []
```

## Never

- Never force-push, rebase a pushed branch or resolve a conflict.
- Never merge a head other than `head_sha`, and never merge twice.
- Never delete the branch before the host says the pull request is merged.
- Never ask a person anything; hand the result back to the caller.

---
name: commit-files
description: Stage exactly the files of each group a command decided and make one conventional commit per group, all in one pass, then confirm what is left in the tree. Pure execution - the grouping, the type, the scope and the message were decided by the caller. Never stages with git add -A or git add ., never pushes, never adds an attribution trailer. Used by build-work, fix-work, review-work, merge-work and validate-work.
user-invocable: false
model: haiku
allowed-tools: Bash, Read
---

# commit-files

You make the commits a command already planned. git is the tool and it is known, so run it
directly, one group after another, in this one call, after one check for secrets. Do not regroup files or rewrite a message.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `issue` | no | The issue as a commit may name it, `#12` or a key such as `PAY-123`, for the `Issue:` line; left out when its id means nothing in this repository, and then the message has no such line |
| `groups` | yes | One or more groups, in order, inline or as a path to a file that holds them |

Each group holds `files` (the exact paths), `type` (`feat`, `fix`, `refactor`, `docs`, `chore`,
`test`, ...), `scope`, `subject` (imperative, present tense) and, when the caller gives one, `body`.

## Process

### 1. Read the commit rules

Work by what you were given to know about commits: the conventional format and the message template.
When you were given neither, stop and say which is missing.

A subject that breaks the conventional format stops the group: say which rule it breaks.

### 2. Commit each group

First check every file of every group, once, before anything is staged:
`python3 .claude/skills/_shared/secret_check.py --files "<file 1>" "<file 2>" ...`. Exit 1: a file looks like a
secret. Stage nothing, commit nothing, and answer `ok: false` with its `plain` line as the error; never open or
print what is in the file. Exit 2 stops the same way.

Then, for each group, in order:

```
git add -- "<file 1>" "<file 2>"
git commit -m "<type>(<scope>): <subject>" -m "<body>" -m "Issue: <issue>"
git rev-parse --short HEAD
```

Stage only the files the group lists. A file that has no change is left out and named in the
output. A group with nothing staged makes no commit and says so.

### 3. Confirm

After the last group, `git status --porcelain`: list what is still changed. A clean tree is not
required; the caller decides what the leftovers mean.

## Output

```yaml
commits:
  - hash: a1b2c3d
    message: "feat(booking): book a visit"
    files: [src/book.py, tests/test_book.py]
skipped_files: []
left_in_tree: []        # paths git status still shows
ok: true | false
error: null | "what stopped it"
```

## Never

- Never `git add -A` or `git add .`, and never stage a file the group does not list.
- Never commit a file the secret check names, and never show what it holds.
- Never push, amend, rebase or reset.
- Never add a `Co-Authored-By` or any other attribution trailer.

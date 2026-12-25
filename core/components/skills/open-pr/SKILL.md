---
name: open-pr
description: Push the current branch and open its one pull request, or update the one already open - with a title and a body the caller built, against the base the caller names - through the platform adapter's verbs (view-pr, create-pr, edit-issue-body, comment-pr) for GitHub or GitLab, as the project's config says. Writes pr.json with the number, the address and whether the host's base is the one asked for. Never opens a second pull request for a branch and never merges. Used by review-work.
user-invocable: false
model: haiku
allowed-tools: Bash, Read
---

# open-pr

You put a branch up for review. The work is mechanical, so a script does it; you run the script
and hand back what it wrote. You never write the title or the body: the caller built them.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `title` | yes | The pull request's title |
| `body_file` | yes | The file holding the body; it ends with the line that names the issue, `Closes #12` or `Issue: PAY-123`, unless its id means nothing on that host |
| `base` | yes | The branch the change lands on |
| `out` | yes | Where to write `pr.json` |
| `draft` | no | Open it as a draft |

## Process

### 1. Push and open, or update

```
python3 <this skill>/scripts/open_pr.py open --title "<title>" --base <base> \
    --body-file <body_file> --out <out> [--draft]
```

The script reads `tracker.platform` from `.garura/core/config.yaml` and runs only the platform
adapter's verbs, with the commands its reference lists for that platform:

| Step | GitHub | GitLab |
|------|--------|--------|
| Push | `git push -u origin HEAD` | the same |
| Find the open one (view-pr) | `gh pr view --json ...` | `glab mr view --output json` |
| Open one (create-pr) | `gh pr create` | `glab mr create` |
| Update the open one | edit-issue-body: the body is replaced | comment-pr: GitLab has no verb that edits a merge request, so the new body is posted as a note |

With `tracker.platform: local` the pull request is a file in the project, `<issues>/<n>/review/pr.json`,
and no host is called. With no git remote the push is skipped and the script's `note` says so.

### 2. Check

Exit 0: return the record. Exit 1: return the error as it came (a rejected push, a host that
refused); never retry with force and never open a second pull request. Exit 2: the input or the
config is wrong; say which.

## Output

```yaml
pr: <out>
number: <n>
url: <address>
action: opened | updated
updated: body | comment | null
on_target: true | false | null
pushed: true | false
note: null | "There is no git remote, so nothing was pushed."
```

`on_target` false means the open pull request points at another base than the one asked for;
null means the host could not be read. Hand both back as they are: the caller decides.

For a commit made after the pull request is open (a run record), push it alone:

```
python3 <this skill>/scripts/open_pr.py push
```

## Boundaries

- Never merge, close or approve a pull request.
- Never change the title or the body you were given.
- Never call `gh` or `glab` outside the script; never ask a person anything.

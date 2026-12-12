---
name: track-issue
description: Read, find, create, comment on, edit or close one issue on the project's tracker (GitHub or GitLab) through the shared tracker client, and hand back the issue in one shape whatever the host. Create sets the issue's type (Bug, Task, Feature) where the tracker has types and adds it as a label where it has none. Never deletes an issue and never decides what to do with one; the calling command decides. Used by commands that need an issue read or written and have no script of their own for it.
user-invocable: false
model: haiku
allowed-tools: Bash, Read
---

# track-issue

You run one issue action on the tracker and hand back what the tracker says. You do the call; the
command that called you decides what it means. Every call goes through the shared tracker client,
`.claude/skills/_shared/tracker.py`, which reads the platform from `.garura/core/config.yaml`
(`trackers.work`, else `platform`) and runs `gh` or `glab`. Never call `gh` or `glab` yourself.
This skill reads no context: it carries out an action the caller already decided.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `action` | yes | `read`, `find`, `create`, `comment`, `edit_body` or `close` |
| `issue_number` | for `read`, `comment`, `edit_body`, `close` | The issue's number |
| `query` | for `find` | Words to search open issues by |
| `title`, `body` | for `create` | A title of a few words; the body the caller wrote |
| `kind` | no, `create` only | `Bug`, `Task` or `Feature`: the issue's type |
| `labels` | no, `create` only | Labels to add |
| `body` | for `comment`, `edit_body` | The comment, or the new body in full |
| `comment`, `reason` | no, `close` only | A closing comment; `completed` (default) or `not_planned` |

## Process

Run the one command for the action, from the project's root. `T` is
`python3 .claude/skills/_shared/tracker.py`:

| Action | Command |
|--------|---------|
| `read` | `T view-issue --number <n>` |
| `find` | `T find-issues --query "<query>"` |
| `create` | `T create-issue --title "<title>" --body "<body>" [--kind <kind>] [--label <label> ...]` |
| `comment` | `T comment-issue --number <n> --body "<body>"` |
| `edit_body` | `T edit-issue-body --number <n> --body "<body>"` |
| `close` | `T close-issue --number <n> [--comment "<comment>"] [--reason not_planned]` |

Before `comment`, `edit_body` or `close`, run `read`. An issue that does not exist stops the
action; a `close` on an issue already closed does nothing and says so. After `create`, run `read`
on the new number to confirm it exists.

Each command prints one line of JSON. `"ok": false` carries the host's own words in `error`:
hand them back unchanged. Exit 1 means the host refused; exit 2 means bad input.

## Output

Hand back, as YAML:

```yaml
action: read | find | create | comment | edit_body | close
ok: true | false
issue:                      # read, create, comment, edit_body, close
  number: 42
  title: "Patients book their own visits"
  state: open | closed
  type: Bug | Task | Feature | null   # null: no type, or the tracker has no types
  labels: [bug]
  url: "https://..."
  body: "..."               # read only
issues: [...]               # find only: number, title, state, labels
created: true | false
closed: true | false
error: null | "the host's words"
```

## Never

- Never delete an issue, and never close one unless the action is `close`.
- Never assign anyone but the person running the command (`@me`, on create).
- Never call `gh`, `glab` or the host's API directly; only the tracker client.

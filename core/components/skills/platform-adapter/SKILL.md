---
name: platform-adapter
description: The map from each code-host verb (view an issue, open a pull request, merge it, read its checks...) to the exact gh command on GitHub and glab command on GitLab, and the one way to run those verbs - the shared tracker client, .claude/skills/_shared/tracker.py, which reads the platform from the project's config and hands back the same shape on both hosts. Use it to run a verb a script does not already run, or to look up how a verb maps to a host. Never guesses the platform from the git remote.
user-invocable: false
model: haiku
allowed-tools: Bash, Read
---

# platform-adapter

Every command and skill reaches the tracker and the code host one way: the shared tracker client,
`.claude/skills/_shared/tracker.py`. It reads `.garura/core/config.yaml` (`platform`, with its
`github:` or `gitlab:` block, for the code; `trackers.work` for the issues), runs `gh` or `glab`,
and answers with one line of JSON in the same shape on both hosts. This skill says how to run it
and where each verb's host command is written down. It reads no context.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `verb` | yes | One of the verbs below |
| `args` | yes | The verb's named arguments |

## The verbs the client runs

`T` is `python3 .claude/skills/_shared/tracker.py`:

| Verb | Command | Answer |
|------|---------|--------|
| view-issue | `T view-issue --number <n>` | `issue`: number, title, state, body, url, labels, type |
| find-issues | `T find-issues --query "<words>"` | `issues`: the open issues that match |
| create-issue | `T create-issue --title T --body B [--kind Bug] [--label bug]` | `issue`; the kind is the type where the tracker has types, else a label |
| comment-issue | `T comment-issue --number <n> --body B` | `ok` |
| edit-issue-body | `T edit-issue-body --number <n> --body B` | `ok` |
| close-issue | `T close-issue --number <n> [--comment C] [--reason not_planned]` | `ok` |
| open-pr | `T open-pr --head H --base B --title T --body D` | `pr`: number, url |
| update-pr | `T update-pr --number <n> [--title T] [--body D]` | `ok` |
| view-pr | `T view-pr --ref <number or branch>` | `pr`: state (open, merged, closed), head, base, head_sha, mergeable (yes, no, unknown), review (approved, changes_requested, none), merge_id, comments |
| comment-pr | `T comment-pr --number <n> --body B` | `ok` |
| merge-pr | `T merge-pr --number <n> [--style squash] [--sha <head>]` | `ok`; never deletes the branch |
| pr-checks | `T pr-checks --number <n>` | `checks`: state (pass, fail, pending, none) and each check |

`"ok": false` carries the host's own words in `error`. Exit 1: the host refused. Exit 2: bad
input. A script imports the client instead of running it:

```python
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import tracker  # noqa: E402
```

## How each verb maps to a host

`reference/github/verbs.md` and `reference/gitlab/verbs.md` hold the exact host command for
every verb, those above and the ones no command runs today (sub-issues, labels, reviewers,
issue types). Read them to see what the client does, or to run a verb it does not have yet.
A verb that is needed often belongs in the client, with a test, not in a skill's text.

## Process

1. Run the verb through the client, from the project's root.
2. When the verb is not in the client, read `platform:` in `.garura/core/config.yaml`, then run
   the command written for that verb in `reference/<platform>/verbs.md`.
   On GitLab, check `which glab` first; when it is missing, stop with
   "glab CLI not found. Install via: brew install glab or https://gitlab.com/gitlab-org/cli".
3. Hand back the client's JSON, or the raw output and exit code of a reference command.

## Output

```yaml
verb: view-pr
platform: github | gitlab
ok: true | false
result: {...}            # the client's JSON answer, or the raw output of a reference command
exit_code: 0
error: null | "the host's words"
```

## Never

- Never infer the platform from the git remote; the config decides.
- Never fall back from `glab` to `gh`, or from one host to the other.
- Never force-push, delete a branch or merge from here unless the verb is `merge-pr` and the
  caller asked for it.

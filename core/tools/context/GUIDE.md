# Context: how every agent finds it and uses it

Read this before you decide anything. Context is what you decide from. You find it only
through the context tool, run from the project's root folder. Never read a context file by
its path. The working files your own command hands you for this run are not a context
lookup: read them directly. Never answer from what you already know, and never from the
web, without a context update that a person approved.

## The three tiers

- **Short-term context** is the current issue's own folder: its plan, specs and notes, the
  questions asked of a person and the answers. A lookup reads only the issue you work on,
  never another issue. Every context write goes here.
- **Project context** is this project's own context. The tool reads two folders, in this
  order: `core/context`, then the product folder (`product`). It holds what was built for
  this project from the part of Phoenix context it needs, and what people promoted.
- **Phoenix context** is the global context. It holds everything. There is one copy on each
  machine (`~/.phoenix/core/memory`, the folder keeps its old name until a person promotes
  the rename). The tool downloads it the first time a command needs it.

A new project starts with no context of its own, so lookups go up to Phoenix context.

## Find context

```
python3 {tool} search --issue 12 --pattern "password reset" --ignore-case
python3 {tool} find   --issue 12 --glob "**/user-management.md"
python3 {tool} read   --issue 12 --tier phoenix --path knowledge/domains/user-management.md --start 60 --end 64
```

- Give the issue you work on (`--issue`). With no issue, the lookup starts at project context.
- A lookup goes short-term, then project, then Phoenix, and stops at the first tier that
  answers. `answered_by` names that tier.
- To look in one tier only, ask for it: `--tier project` or `--tier phoenix`. (`--tier garura`
  still works and means `project`.) To see every tier, add `--every-tier`.
- The tool never copies a file from Phoenix context. Reading one writes nothing.
- Each answer is one line of JSON. `"ok": false` is an error: read its message. The error
  `tier_missing` means a tier cannot be reached. Say so. It never means "nothing found".

## When no tier answers: raise a context update

Do not guess. Draft the answer as a context update. A person approves or rejects it.

```
python3 {tool} propose --request '{"issue": 12, "missing": "How long a reset link lasts",
  "target_tier": "short-term", "target_path": "12/context/answers/reset-link.md",
  "draft": "A reset link expires after one hour.", "draft_source": "web",
  "sources": [], "requested_by": "<your agent name> (<your command>)"}'
```

- `draft_source` says where the draft came from: `person`, `web`, `model` or `context`.
- An update always goes to the issue's short-term context. It is used only after a person
  approves it and it is applied. Until then no lookup finds it.
- Your work goes on while the update waits, unless you cannot go on without it. Then add
  `"blocking": true` and stop.

## Name what you decided from: the trace

Every decision keeps its trace: the question, the answer, and each step you took (what you
looked for, what you found, and the context lines that said so). Take the tier, path, lines
and fingerprint from the `read` answer.

```
python3 {tool} cite --request '{"issue": 12, "play": "<your command>",
  "question": "Which way back in must a password sign-in offer?", "answer": "Password reset.",
  "decided_by": "<your agent name>",
  "trace": [{"asked": "account recovery for a password sign-in", "found": "password reset is the floor",
             "source": {"tier": "phoenix", "path": "knowledge/domains/user-management.md",
                        "start": 62, "end": 62, "fingerprint": "<from the read answer>"}}]}'
python3 {tool} citations --issue 12 --check
```

A decision that rests on an approved context update names it (`"from_update": "mu-..."`).
When a step's source is the update's written file, the tool names it for you. `cite` refuses
a source that is gone or changed. `citations --check` names every decision whose source no
longer says what it said.

## What you never do

- Never write to project context or Phoenix context yourself. Every context write goes to
  the issue's short-term context, and so does a person's answer to a question. Moving it up
  to project context or Phoenix context is a promotion a person makes on purpose, outside
  your work.
- Never decide from another issue's short-term context, from a context update that is still
  waiting, or from an earlier decision record.

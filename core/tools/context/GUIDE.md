# Context: each role asks for what it needs

Context is what a decision is made from: engineering practice, the project's own knowledge and the
notes of the issue at hand. In a run of a Garura command it reaches you in one way only.

## When you are a sub-agent in a run

- Your brief says your role, the work, the commands to use, and the page that says how to collect, `collecting-context.md`
  among the shared skill texts. Follow it: say your role, the work and the project, see
  with `have` what the issue already holds, and ask with `ask` once for what is missing.
- The tool gives back sections in the words they were written in, never a page or a place, and you look for
  none. What nothing answers and your work needs, you research or hand back as a question, as that page says;
  an answer from the model or the web waits for a person's yes.
- When the finder cannot run, `ask` answers from the plain word search and says `degraded`: judge those sections yourself. `finder_unavailable`
  means both searches failed; say so, and go on without that guidance.
- The files the command hands you for this run (the brief, the plan, the feature pages) are not context.
  Read them directly.

Commands and skills never call the tool and never read a page; a skill uses what its sub-agent hands it.

The rest of this guide is for the commands' scripts and for a person at a terminal.

## The three tiers

- **Short-term context** is the current issue's own folder: its notes, the questions asked of a person and
  the answers, and what its roles were told. A lookup reads only the issue you work on, never
  another issue. Every context write goes here, except a lesson a person approved in `/learn-work`.
- **Project context** is this project's own: `core/context`, then the product model of the product the work is on
  (`product/product/<name>`: the one the issue's run kept, else the only one; `--product <name>` on a lookup names it). It holds
  what people promoted into it: each lesson a person said yes to in `/learn-work` is written to
  `core/context/<shelf>/<slug>.md`, on the shelf `standards`, `design`, `domain-knowledge`,
  `work-intelligence` or `templates`. `judge` says before that which lessons are worth learning. A new project starts with none, so lookups go up.
- **Phoenix context** is the global context and the only home of practice pages, one copy on each machine
  (`~/.phoenix/core/context`, or its old name `~/.phoenix/core/memory` on a machine that has only that one). The tool
  downloads it when it is first needed, and brings it up to date before it names a page as missing. When it cannot be
  reached, a lookup that needs it fails with `tier_missing` and says why; nothing stands in for it. Say so, and stop.

## Find and gather

```
python3 {tool} search --issue 12 --pattern "password reset" --ignore-case
python3 {tool} find   --issue 12 --glob "knowledge/domains/*.md"
python3 {tool} read   --issue 12 --tier phoenix --path knowledge/domains/user-management.md --start 60 --end 64
python3 {tool} gather --issue 12 --for-command design-tech --page standards/templates/adr.md --for author-decision --why "..." --must
```

- A lookup goes short-term, then project, then Phoenix, and stops at the first tier that answers;
  `answered_by` names it. `--tier phoenix` looks in one tier, `--every-tier` in all. With no issue, it
  starts at project context.
- `gather` copies whole pages, with that same order, to `<issue>/context/<command>/pages/`, and keeps
  `gather.json` beside them: each page's tier, path, version, fingerprint, reader and reason, and each
  page no tier holds. It exits 1 when a `--must` page is missing. In a run the gatherer uses the `add`
  command of its brief instead, which also checks the command's list.
- Each answer is one line of JSON. `"ok": false` is an error: read its message. `tier_missing` means a
  tier cannot be reached. Say so. It never means "nothing found".

## When no tier answers: raise a context update

Draft the answer as a context update. A person approves or rejects it, and until then no lookup finds it.

```
python3 {tool} propose --request '{"issue": 12, "missing": "How long a reset link lasts",
  "target_tier": "short-term", "target_path": "12/context/answers/reset-link.md",
  "draft": "A reset link expires after one hour.", "draft_source": "web",
  "sources": [], "requested_by": "<who> (<command>)"}'
```

`draft_source` is `person`, `web`, `model` or `context`. With `"blocking": true` the work waits for it.

## The trace of a decision

`cite` records the question, the answer, and each step with the context lines that said so; it refuses a
source that is gone or changed. `python3 {tool} citations --issue 12 --check` names every decision whose
source no longer says what it said.

## What nobody does

- Never write to project context, except through the tool: a person's yes in `/learn-work` is the promotion that writes
  a lesson there, as a context update with the target tier `project`, decided and applied.
- Never write to Phoenix context. `/learn-work --promote-to-phx` submits a lesson of project context as a draft
  (`rule draft`, `rule submit`); Phoenix context's reviewer accepts or refuses it.
- Never decide from another issue's folder (only `judge` reads there, the notes of what was seen once), from an update that still waits, or from an earlier decision
  record.

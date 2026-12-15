# Context: one agent gathers it, everyone else reads copies

Context is what a decision is made from: engineering practice, the project's own knowledge and the
notes of the issue at hand. In a run of a Garura command it reaches you in one way only.

## When your brief says that you collect what you must know yourself

Then only your brief and the page it names say how, and the rest of this guide is not for you. `/design-tech` works this
way today: each agent asks the context tool in its own role and is given the sections that fit, never a page. The command
itself asks nothing. The other commands still work as follows.

## When you run a command, a skill or an agent other than the gatherer

- The pages are already in the run's own folder, `pages/` in the command's working folder. A script
  copied the ones the command must have when the run started, and the `context-gatherer` agent added
  the ones this work needs. Read the copies your skill names or your brief lists.
- Never call the context tool, and never read a context page anywhere else. The run check finds a call
  in the session record, and the run then closes as incomplete.
- When a page you need is not there, stop and say which one. Never go on from what you already know, and
  never take the answer from the web, without a context update that a person approved.
- When a decision rests on a line of a page, put it in `rests-on/<your name>.json` beside the `pages`
  folder, or in `rests_on` of your answer when you may not write there: the question, the answer, the
  page and the lines. The command's script records it.
- The files the command hands you for this run (the brief, the plan, the feature pages) are not context
  pages. Read them directly.

The rest of this guide is for the gatherer, for the commands' scripts, and for a person at a terminal.

## The three tiers

- **Short-term context** is the current issue's own folder: its notes, the questions asked of a person and
  the answers, and the pages gathered for its runs. A lookup reads only the issue you work on, never
  another issue. Every context write goes here.
- **Project context** is this project's own: `core/context`, then the product model (`product/product`). It holds
  what people promoted into it. A new project starts with none, so lookups go up.
- **Phoenix context** is the global context, one copy on each machine (`~/.phoenix/core/context`, or its old
  name `~/.phoenix/core/memory` on a machine that has only that one). The tool downloads it when it is first needed. When
  it cannot be reached, or lacks a page once it is up to date, the pages that came with the install stand in:
  the tier stays `phoenix` and the version starts with `shipped-`. Phoenix wins for every page it holds.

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

- Never write to project or Phoenix context. Moving something up from the issue is a promotion a person
  makes on purpose, outside the work.
- Never decide from another issue's folder, from an update that still waits, or from an earlier decision
  record.

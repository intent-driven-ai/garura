# ADR — Decision Record Template

> The one template every decision record is written from (#632). An ADR records a decision about
> how the product or Garura is built: `<arch>/adr/NNN-<slug>.md` in a project (Garura's own are in its
> `docs/adr/`), read by people. `design-tech`
> writes the ADRs of a technical design from it, through the `author-decision` skill;
> `adr.py lint` (in that skill) checks a record against it. It checks the shape, never the merit:
> whether a decision is *right* is a person's call (`knowledge/review/adrs.md`). ADRs written
> before it stay as they are until they are reviewed (#632, A4).
>
> A product decision a person states while specifying is not an ADR: `specify-product` records it
> in the product model's README and supersedes the pages it replaces (ADR 075 §5).

## When this applies

When a choice that is hard to undo is written down as a decision record, or a record is checked before a person
accepts it.

## Core fields

| Field | What it holds | Required |
|-------|---------------|----------|
| `id` | The three-digit number (`031`) | yes |
| `title` | The decision in one line, as a statement — not a topic | yes |
| `status` | `proposed`, `accepted`, `superseded` or `rejected`. Only a person moves it to `accepted` or `rejected`. A record superseded in full is retired: deleted, with one line in the register | yes |
| `date` | When it was decided (accepted), or proposed | yes |
| `level` | `framework`, `product`, `capability` or `feature` | yes |
| `node_ref` | The part of the product it affects (a capability or feature page); empty for a framework ADR | product levels |
| `accepted_by` | The PERSON who accepted it; empty while proposed. The **Decided by:** line | once accepted |
| `decided_in` | Where it was decided — the issue, the run, the review | yes |
| `supersedes` | Older ADRs it replaces, in full or in part (each with what part) | when any |
| `amends` | Older ADRs it changes in part, and what part | when any |
| `superseded_by` / `amended_by` | The forward pointers, the ONLY fields ever written on an accepted ADR after it is accepted, for a part it no longer holds; a record superseded in full is retired instead | when any |
| `affects` | The files, rules, schemas, commands and agents the decision changes | yes |
| `ice_impact` | The agent intents (ICE) the decision changes, or `none` — and why | yes |
| `business_intent_check` | `none` — no business intent changes; `kind` — it changes the Business Intent *kind* (framework doctrine), no person's intent; `instance` — it would change a person's business intent: the person is asked, it is never applied by the ADR | yes |
| `related` | ADRs and issues to read with it | no |
| `context` | Why a decision is needed now: the situation and the forces | yes |
| `decision` | What is decided, in plain words, numbered when there are several parts | yes |
| `consequences` | What gets better and what gets harder or riskier | yes |
| `alternatives` | Each option not taken, and why not | yes |
| `for_the_accepter` | What the person who accepts it must know before deciding: each point found on the way that the person did not ask about. Each point names what it is and where, the detail of what is wrong or worth knowing, why it matters and for whom, what this decision does about it, and what the person decides | when any |
| `work_this_creates` | Follow-up work the decision opens | no |
| `references` | Sources: decisions, issues, files | no |

**Rules**

- An accepted ADR is never edited. A new ADR supersedes or amends it, and the older one gains
  only its forward pointer (`superseded_by` / `amended_by`) for the part it no longer holds.
- When a new ADR supersedes an older one in full and is accepted, the older file is deleted
  (`adr.py accept`, or `adr.py pointer --kind superseded --what full`). Git history keeps it.
- Every ADR it supersedes or amends in part names it back through that pointer, in both directions.
- `<arch>/adr/_index.md` is the register: one line for each record that stands (number, title,
  status) and one for each retired record (number, title, "Retired, replaced by ADR NNN; deleted
  in <the commit>"), nothing more. It is rebuilt after each acceptance (`adr.py index`). A link
  to a retired record reads as plain text, "ADR NNN (retired)".
- An ADR never changes a person's business intent. `business_intent_check: instance` stops the
  ADR from being applied and goes to the person (ADR 031: only a person confirms or drops a
  business intent).
- An ADR is always written as `proposed`. Only a person accepts it, and it is written as
  `accepted` only after their explicit yes.
- A point for the person who accepts it is written for someone who was not in the work. It
  names the thing by its plain name and its place, and gives the detail itself (the lines, the
  names, the dates), not a summary. A point that only says "the page is out of date" or "the
  agent broke a rule", without which page, out of date how, which agent or which rule, is not
  finished.

## The shape

File: `<arch>/adr/NNN-<slug>.md`. Headings in this order; header lines are bold field lines.

```markdown
# ADR NNN — <Title as a statement>

**Status:** Proposed | Accepted | Rejected
**Date:** YYYY-MM-DD
**Level:** framework | product | capability | feature
**Decided by:** <person> · **Decided in:** #<issue> (<what kind of work>)
**Supersedes:** ADR MMM (<in full | in part — what part>) · …            (omit when none)
**Amends:** ADR MMM — <what part> · …                                      (omit when none)
**Affects:** <files, rules, schemas, commands, agents>
**ICE impact:** <the agent intents it changes, or "none — <why>">
**Business intent check:** none | kind — <which kind> | instance — <flagged to the person>
**Related:** <ADRs and issues>                                              (optional)

## Context

<Why a decision is needed now.>

## For the Person Who Accepts This                                         (when any)

### <The point, as a plain statement>

- **What and where:** <its plain name and its place: a file, a page, an agent, a tier>
- **What is wrong, or worth knowing:** <the detail itself: the lines, the names, the dates>
- **Why it matters:** <what goes wrong, and for whom>
- **What this decision does:** <what changes, or "nothing — <why>">
- **What you decide:** <the choice left to the person, or "nothing">

## Decision

<What is decided. Number the parts when there are several: "### 1. …">

## Consequences

### Positive

- <…>

### Negative / Risks

- <…>

## Alternatives Considered

- **<Option>** — <why not>.

## Work This Creates                                                         (optional)

- <…>

## References                                                                (optional)

- <…>
```

A forward pointer on an older ADR is written into its `**Status:**` line only:
`Accepted — amended in part by [ADR MMM](MMM-<slug>.md): <what changed>` or
`Accepted — superseded by [ADR MMM](MMM-<slug>.md): <the part>`. A record superseded in full gets
no pointer: it is deleted, and the register lists it as retired.

## Gold example

ADR 076 (Garura's own `docs/adr/076-memory-is-renamed-context-and-is-still-read-only-through-its-tool.md`) is
written from this template. Its header reads:

```markdown
# ADR 076 — Memory Is Renamed Context, and Is Still Read Only Through Its Tool

**Status:** Proposed
**Date:** 2026-12-12
**Level:** framework
**Decided by:** — (proposed; the person who accepts it signs here) · **Decided in:** #1084 (rewrite of Garura into 11 commands)
**Amends:** ADR 035 — the word only: "memory", "the memory tool" and "a memory update" become "context", "the context tool" and "a context update"
**Affects:** the context tool, its guide, the installer, the context folder, `core/config.yaml`, the docs
**ICE impact:** none of substance — every command's ICE that names memory says context instead
**Business intent check:** none — a word changes; no business intent and no kind changes
```

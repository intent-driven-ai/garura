---
name: author-project-architecture
description: Propose the architecture of the whole project, with its technology, for /design-architecture — its style, its main parts (each with one job and its technology as a real product and version), and its seams (what crosses between two parts) — as the full next version in proposal.yaml, every item proposed with its reasons and its source (the project's file and lines, a memory file and lines, or an approved memory update). It reads only gathered.json and the copies its agent put in short-term memory (the project's code facts, the Phoenix memory architecture and technology learnings with their conditions, the version in force if any, the product profile and the business intents). A choice no source answers is a gap with no answer; the skill lists what must be raised under to_raise and never raises a memory update itself. An update run proposes the full next version that replaces the one in force, keeps each unchanged item as it is, and lists each change with what it replaced and why. Never designs a slice and never goes against the project's code without a change that says why. Generative artifact production for /design-architecture, through tech-designer. Use when /design-architecture needs the project's architecture proposed, or proposed again after the architect sends part of it back.
user-invocable: false
model: opus
allowed-tools: Read, Write, Glob, Grep
---

# author-project-architecture

The architect sets the project's architecture once for the whole project, and updates it when the
project outgrows it. Every slice is then designed and built on the architecture in force. This
skill writes the proposal the architect reads: the style, each main part with its one job and its
technology, and each seam with what crosses it, each with its reasons and its source.

Its agent, tech-designer, gathers everything first through the memory tool (the project's memory
and code, then Garura memory, then Phoenix memory) and writes `gathered.json`. This skill reads only
that file and the copies it names. It never calls the memory tool, never researches, and never
answers from what it knows by itself. The play's `check_proposal.py` checks the proposal after it,
and the architect confirms or sends back each item. This skill confirms nothing.

## Input

`<W>` is the run's working folder, `.garura/project/issues/<issue>/context/design-architecture/`.

| Field | Required | Meaning |
|-------|----------|---------|
| `gathered` | yes | `<W>/gathered.json`: `current_version` (a number, or null when no architecture is in force), `project_facts` (each `{fact, source}`, the source in the `project:` form), `learnings` (each `{path, tier, start, end, fits_when}`), `profile` (a path or null), `intents` (paths), `memory_updates_raised` (each `{id, need}`, with `status` when the agent knows it) |
| `memory` | yes | The short-term copies of the learnings, the profile and the intents, under `.garura/project/issues/<issue>/context/memory/`, with `manifest.json` (tier, path and copy of each) |
| `current` | yes when `current_version` is a number | `<W>/current.yaml`: the agent's copy of the version file in force |
| `date` | yes | The run's date, `YYYY-MM-DD` |
| `send_back` | no | Fix mode: the item keys the architect sent back (`style`, `part:<id>`, `seam:<from>-><to>`) with their words |
| `problems` | no | Fix mode: the `problems` of `<W>/proposal-check.json` |
| `out` | yes | `<W>/proposal.yaml` |

## Process

1. **Read only what the agent named.** Read `gathered.json`, each copy the manifest names, and
   `current.yaml` when there is one. Open no other file. Never read a memory file by its tier path
   and never take a fact from your own knowledge or the web.
2. **Read the conditions.** From the profile, note the product's stage, its users, its team size,
   how often it deploys and the quality levels it commits to. From the intents, note what the
   product must do and for whom. These conditions choose among the learnings, and they size each
   choice: a choice meets the profile's levels without going far beyond them.
3. **Start from the code.** Each project fact is a choice the code already made: a framework in a
   package file, a database in a settings file, a module layout. Propose it as it is, with the fact's
   `project:` source. Never propose a different product or version for a job the code already
   settles, unless this is an update run and the change says why (step 8).
4. **Match each learning.** For each choice the code does not settle, find the learning whose
   `fits_when` (its `conditions`) matches the conditions of step 2. When two match, take the one
   whose conditions match more of them, and say why in `reasons`. A learning's `evolve_when` names
   when it is outgrown: when the project is already past that point, the learning does not fit.
   The source is `memory:<tier>:<path>:<start>-<end>`, taken from that learning's entry in
   `gathered.json`, with the lines that say the choice.
5. **Write the style.** One value (for example "modular monolith" or "separate services"), its
   reasons and its source.
6. **Write the parts.** Each part has a short unique `id`, one `job` no other part holds, and its
   `technology` as a real `product` and a `version` with a digit in it ("PostgreSQL" "16", never "a
   relational database"). Name the parts the whole project needs, never the parts one slice passes
   through. An outside platform the product uses is a part when the project depends on it.
7. **Write the seams.** Each seam joins two part ids and says in `crosses` what goes across it, and
   how ("booking requests as JSON over HTTPS"). At most one seam for each pair of parts in one
   direction; when two things cross the same way, name both in one `crosses`.
8. **Update run** (`current_version` is a number). Propose the full next version: `version` is
   `current_version + 1` and `replaces` is `current_version`. Copy each item that does not change
   exactly as it is in `current.yaml`, with its `confirmed_by` and `confirmed_at`, and give it no
   `status`. Write each new or changed item with `status: proposed`. For each new, changed or removed
   item, add one entry to `changes`: `what` (in plain words), `replaced` (the id or value it replaced,
   or null for a new item) and `why` (the project fact or the learning that says the old choice is
   outgrown). A choice that goes against the project's code is allowed only here, with a change that
   says why.
9. **First run** (`current_version` is null). `version: 1`, `replaces: null`, `changes: []`.
10. **Gaps.** A choice no project fact, no learning and no approved memory update answers is not
    made. Write it under `gaps` as `{need: "<what is missing>", memory_update: null}`, and give it
    no answer, no product and no default. List it under `to_raise` (see Output). The skill never
    writes a memory update itself. A need already in `memory_updates_raised` keeps that id in
    `memory_update` and is not listed under `to_raise` again.
11. **Approved memory updates.** Use `update:<mu-id>` as a source only for an update in
    `memory_updates_raised` whose `status` is `approved`. An update that is waiting, or has no
    status, is not a source: the choice stays a gap with that id.
12. **Search what you wrote.** Take out any slice id (`sl-`), the word "slice" used as the scope of
    an item, any real person's name, and any source not in one of the three forms. Every item has a
    source, or it is a gap.
13. **Fix mode.** Rewrite only the items the architect sent back or the check names, and keep every
    other item as it is. An item the architect sent back with their words is proposed again from
    the sources with those words in mind, or moved to `gaps` when no source supports what they ask.

## Output

`<W>/proposal.yaml`, in the shape of the version file, with `status: proposed` in place of
`confirmed_by` and `confirmed_at` on every new or changed item, and a `to_raise` list:

```yaml
kind: architecture
version: 1
replaces: null
date: 2026-12-11
style: { value: "modular monolith", reasons: "...", source: "memory:phoenix:knowledge/architecture/modular-monolith.md:12-18", status: proposed }
parts:
  - id: web
    job: "serves the booking pages"
    technology: { product: "Next.js", version: "15.1" }
    reasons: "..."
    source: "project:package.json:12-12"
    status: proposed
seams:
  - from: web
    to: api
    crosses: "booking requests as JSON over HTTPS"
    reasons: "..."
    source: "memory:phoenix:knowledge/architecture/modular-monolith.md:30-34"
    status: proposed
gaps:
  - need: "a queue for appointment reminders"
    memory_update: null
changes: []
proposed_not_confirmed: []
to_raise:
  - need: "a queue for appointment reminders"
    missing: "Which message queue, with its version, fits a small clinic product that sends reminders"
    draft: null
    draft_source: null
    sources: []
```

Each `to_raise` entry carries the `need` exactly as its gap writes it, `missing` (the question the
memory update asks), and a `draft` with its `draft_source` (`memory` or `person`) and `sources` only
when the inputs suggest an answer; else `draft: null`, and the agent researches before it raises.
The agent raises each one, writes its id into the matching gap's `memory_update`, and takes the
`to_raise` list out before the play's check runs.

And a result for the agent:

```json
{"proposal": "<W>/proposal.yaml", "version": 1, "replaces": null,
 "items": ["style", "part:web", "part:api", "part:store", "seam:web->api", "seam:api->store"],
 "kept": [], "gaps": ["a queue for appointment reminders"], "to_raise": 1, "missing": []}
```

## Rules

- The whole project, never one slice (C1, F1). One style; parts each with one job, unique across
  parts; each technology a real product with a version; each seam between two parts it names, with
  what crosses it.
- Every choice has a source in one of three forms (C2, C3, F2): `project:<repo path>:<start>-<end>`,
  `memory:<tier>:<path>:<start>-<end>` from a learning in `gathered.json`, or `update:<mu-id>` for
  an approved memory update. Nothing comes from what the model knows by itself.
- A choice no source answers is a gap with no answer (C3, C8, F3, F7). It names its memory update
  once the agent raises it, and the rest of the proposal goes on.
- The project's code wins (C5, F4). A choice never goes against what the code already uses, unless
  an update run's change says why.
- An update is a new version (C6, C7, F5, F6). It names the version it replaces, keeps each
  unchanged item as it is, and says for each change what it replaced and why. One answer for each
  job.
- The skill proposes; only the architect confirms (C4). It writes no `confirmed_by` and no
  `confirmed_at` of its own.
- It writes only `<W>/proposal.yaml` (C9).
- Plain words (ASD-STE100) and personas, never a real person's name (C11).

## When it cannot do the work

It writes no guess and no default. It writes the result with what stopped it:

- `gathered.json` is missing or is not JSON, or a copy it names is missing: the result lists it
  under `missing`, and no proposal is written.
- `current_version` is a number and `current.yaml` is missing: the result lists it under
  `missing`, and no proposal is written, because an update cannot keep what it cannot read.
- No project fact and no learning answers the style or any part: write the proposal with those as
  gaps and their `to_raise` entries; an empty `parts` list fails the play's check, which is right,
  and the architect sees why.

## Example

A clinic booking product: patients book a visit on a web page, and the page calls an API. No
architecture is in force. `gathered.json` holds three project facts (`package.json` names Next.js
15.1 for the pages; `api/pyproject.toml` names FastAPI 0.115 for the API; `api/settings.py` names a
PostgreSQL 16 connection) and two learnings: `knowledge/architecture/modular-monolith.md` (fits a
small team that deploys together) and `knowledge/architecture/internal-product-persistence.md`. The
profile says one small team, early stage, a few hundred bookings a day.

- Style: "modular monolith", from the modular-monolith learning, lines 12-18: one team deploys
  everything together, and the profile's load is small.
- Parts: `web` (serves the booking pages; Next.js 15.1; `project:package.json:12-12`), `api` (takes
  and checks bookings; FastAPI 0.115; `project:api/pyproject.toml:8-8`), `store` (keeps patients,
  doctors and bookings; PostgreSQL 16; `project:api/settings.py:21-24`).
- Seams: `web -> api` crosses "booking requests and free slots as JSON over HTTPS"; `api -> store`
  crosses "booking rows over the database's own connection". Each names the learning lines that
  say so.
- Gap: the clinic wants a text reminder the day before a visit, and no learning or code names a
  queue. The gap "a queue for appointment reminders" holds `memory_update: null` and has a
  `to_raise` entry. The agent raises it and writes its id.

Six months later the clinic adds a search for doctors by skill, and the code now holds an
OpenSearch 2.17 client. The update run proposes version 2 with `replaces: 1`, copies style, `web`,
`api`, `store` and both seams as they are, adds part `search` (finds doctors by skill; OpenSearch
2.17; `project:api/search/client.py:3-9`) and seam `api -> search`, each `status: proposed`, and
writes the change `{what: "added part search", replaced: null, why: "patients search doctors by
skill, and the store's own text search was too slow at the profile's level"}`.

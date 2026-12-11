---
name: author-project-surfaces
description: Propose the surfaces of the whole project, for /design-surface — each surface with its kind from the surface rule's list (web_dashboard, server_api, cli, library, service_read_model), who opens it and what they do there, its properties (what it offers and how it behaves) and its guidelines (what every design on it must handle, each serving a property of its surface or a quality level of the product profile) — as the full next version in proposal.yaml, every item proposed with its reasons and its source (the project's file and lines, a memory file and lines, or an approved memory update). It reads only gathered.json and the copies its agent put in short-term memory (the project's code facts, the surface rule, the surface learnings from Garura and Phoenix memory with their lines, the version in force if any, the product profile and the business intents). A surface whose kind the list does not hold, or a part no source answers, is a gap with no answer; the skill lists what must be raised under to_raise and never raises a memory update itself. An update run proposes the full next version that replaces the one in force, keeps each unchanged item as it is, and lists each change with what it replaced and why. Never chooses a slice's surface and never changes the profile. Generative artifact production for /design-surface, through tech-designer. Use when /design-surface needs the project's surfaces proposed, or proposed again after the product owner sends part of them back.
user-invocable: false
model: opus
allowed-tools: Read, Write, Glob, Grep
---

# author-project-surfaces

The product owner declares each surface the project has, once for the whole project, and updates
the surfaces when the project gains or drops one or a surface must change. A surface is a place
where a person, or another system, opens the product to use it. Every design on a declared surface
then follows its properties and guidelines. This skill writes the proposal the product owner reads.

Its agent, tech-designer, gathers everything first through the memory tool (the project's memory
and code, then Garura memory, then Phoenix memory) and writes `gathered.json`. This skill reads only
that file and the copies it names. It never calls the memory tool, never researches, and never
answers from what it knows by itself. The play's `check_proposal.py` checks the proposal after it,
and the product owner confirms or sends back each item. This skill confirms nothing.

## Input

`<W>` is the run's working folder, `.garura/project/issues/<issue>/context/design-surface/`.

| Field | Required | Meaning |
|-------|----------|---------|
| `gathered` | yes | `<W>/gathered.json`: `current_version` (a number, or null when no surfaces are in force), `project_facts` (each `{fact, source}`, the source in the `project:` form), `learnings` (each `{path, tier, start, end, fits_when}`: the surface rule and the learnings for each kind of surface), `profile` (a path or null), `intents` (paths), `memory_updates_raised` (each `{id, need}`, with `status` when the agent knows it) |
| `memory` | yes | The short-term copies of the learnings, the surface rule, the profile and the intents, under `.garura/project/issues/<issue>/context/memory/`, with `manifest.json` (tier, path and copy of each) |
| `current` | yes when `current_version` is a number | `<W>/current.yaml`: the agent's copy of the version file in force |
| `date` | yes | The run's date, `YYYY-MM-DD` |
| `send_back` | no | Fix mode: the item keys the product owner sent back (`surface:<id>`, `property:<surface>/<id>`, `guideline:<surface>/<id>`) with their words |
| `problems` | no | Fix mode: the `problems` of `<W>/proposal-check.json` |
| `out` | yes | `<W>/proposal.yaml` |

## Process

1. **Read only what the agent named.** Read `gathered.json`, each copy the manifest names, and
   `current.yaml` when there is one. Open no other file. Never read a memory file by its tier path
   and never take a fact from your own knowledge or the web.
2. **Read the kinds list.** The surface rule's copy (`standards/rules/surface-contract.md`) holds
   the one list of kinds: `web_dashboard` (opened in a browser), `server_api` (an endpoint a person
   or another system calls), `cli` (a command a person runs), `library` (code another program
   imports), `service_read_model` (an internal service with no user surface). Use only these
   values. When the copy is missing, write no surface and list it under `missing`.
3. **Find the surfaces.** Start from what the project holds: the commands its code installs, the
   pages it serves, the endpoints other systems call, the apps it ships, the packages it publishes,
   what a person gave when the product was specified, and who asks for each business intent. The
   profile's rough list of surfaces is a proposal to check against them, never a source by itself
   unless its own lines say the surface. Only surfaces are declared: a file the product hands out,
   such as an export, is not a surface. A doubtful case is proposed with its reasons, and the
   product owner decides.
4. **Write each surface.** A short unique `id`, its `kind` from the list, `opened_by` (a persona,
   never a real name), `does_there` (what that person does there), its reasons and its source. A
   surface whose kind the list does not hold (for example a mobile app) is not written under
   `surfaces`: it is a gap (step 8).
5. **Write its properties.** What the surface offers and how it behaves: for a browser page, for
   example, the screen sizes it serves and whether one layout reflows across them; for a command
   line, how each piece of work starts and how the person answers. Each property has an id (`p1`,
   `p2`, ...) unique on its surface, a `text`, its reasons and its source. What the code already
   shows (a component library, a style guide, the commands it installs) is described as it is.
6. **Write its guidelines.** What every design on the surface must handle: for example working
   within the project's design system, keyboard access, or how a command reports back. Each
   guideline has an id (`g1`, `g2`, ...) unique on its surface, a `text`, `serves`, its reasons and
   its source. `serves` is a property id of the same surface, or `profile:<quality level name>` for
   a quality level the profile commits to (for example `profile:accessibility`). A guideline meets
   the profile's level and never raises or changes it. A guideline that serves neither is not
   written.
7. **Match each learning.** For each part the project does not settle, use the learning whose
   `fits_when` matches the surface's kind and the profile's conditions. The source is
   `memory:<tier>:<path>:<start>-<end>`, taken from that learning's entry in `gathered.json`, with
   the lines that say the part.
8. **Gaps.** A part no project fact, no learning and no approved memory update answers is not
   made. Write it under `gaps` as `{need: "<surface id>: <what is missing>", memory_update: null}`,
   with no answer and no default, and list it under `to_raise` (see Output). A surface with no
   kind in the list is a gap `{need: "<surface name>: a <what it is> surface (no kind for it in the
   surface rule)", memory_update: null}`. A surface with no property, or no guideline, that a source
   answers has a gap that names the missing one by its surface id. The skill never writes a memory
   update itself. A need already in `memory_updates_raised` keeps that id and is not listed under
   `to_raise` again.
9. **Approved memory updates.** Use `update:<mu-id>` as a source only for an update in
   `memory_updates_raised` whose `status` is `approved`. An update that is waiting, or has no
   status, is not a source: the part stays a gap with that id.
10. **Update run** (`current_version` is a number). Propose the full next version: `version` is
    `current_version + 1` and `replaces` is `current_version`. Copy each surface, property and
    guideline that does not change exactly as it is in `current.yaml`, with its `confirmed_by` and
    `confirmed_at`, and give it no `status`. Write each new or changed item with `status: proposed`.
    A changed property or guideline gets a new id, never the old id with new words. For each new,
    changed or removed item, add one entry to `changes`: `what`, `replaced` (the item key it
    replaced, or null for a new item) and `why` (the project fact or the learning behind it).
11. **First run** (`current_version` is null). `version: 1`, `replaces: null`, `changes: []`.
12. **Search what you wrote.** Take out any slice id (`sl-`), any choice of one slice's surface or
    tester, any change to the profile, any real person's name, and any source not in one of the
    three forms. Every item has a source, or it is a gap.
13. **Fix mode.** Rewrite only the items the product owner sent back or the check names, and keep
    every other item as it is. A sent-back item is proposed again from the sources with the
    product owner's words in mind, or moved to `gaps` when no source supports what they ask.

## Output

`<W>/proposal.yaml`, in the shape of the version file, with `status: proposed` in place of
`confirmed_by` and `confirmed_at` on every new or changed item, and a `to_raise` list:

```yaml
kind: surfaces
version: 1
replaces: null
date: 2026-12-11
surfaces:
  - id: loans-web
    kind: web_dashboard
    opened_by: "the library member"
    does_there: "finds a book, borrows it and sees when it is due back"
    reasons: "..."
    source: "project:web/app/routes.ts:4-19"
    status: proposed
    properties:
      - id: p1
        text: "one layout that reflows from a phone screen to a desktop screen"
        reasons: "..."
        source: "memory:phoenix:knowledge/technology/ux-responsive-default-adaptive-on-evidence.md:14-22"
        status: proposed
    guidelines:
      - id: g1
        text: "every screen is built from the library's component set and its design tokens"
        serves: "p1"
        reasons: "..."
        source: "project:web/styles/tokens.css:1-40"
        status: proposed
gaps:
  - need: "loans-mobile: a mobile app surface (no kind for it in the surface rule)"
    memory_update: null
changes: []
proposed_not_confirmed: []
to_raise:
  - need: "loans-mobile: a mobile app surface (no kind for it in the surface rule)"
    missing: "Which surface kind, with which properties, holds a mobile app that members open"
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
 "items": ["surface:loans-web", "property:loans-web/p1", "guideline:loans-web/g1", "surface:loans-cli"],
 "kept": [], "gaps": ["loans-mobile: a mobile app surface (no kind for it in the surface rule)"],
 "to_raise": 1, "missing": []}
```

## Rules

- The whole project, never one slice (C1, F1). Each surface has one kind from the list, who opens
  it, what they do there, at least one property and one guideline, or a gap that names the missing
  one. A kind the list does not hold is a gap.
- Every part has a source in one of three forms (C2, C3, F2): `project:<repo path>:<start>-<end>`,
  `memory:<tier>:<path>:<start>-<end>` from a learning in `gathered.json`, or `update:<mu-id>` for
  an approved memory update. Nothing comes from what the model knows by itself.
- A part no source answers is a gap with no answer (C3, C8, F3, F7). It names its memory update once
  the agent raises it, and the rest of the proposal goes on.
- Each guideline serves a property of its own surface or a quality level of the profile, and never
  changes the profile (C4, F4).
- An update is a new version (C6, C7, F5, F6). It names the version it replaces, keeps each
  unchanged item as it is, and says for each change what it replaced and why. One answer for each
  property and guideline of a surface.
- The skill proposes; only the product owner confirms (C5). It writes no `confirmed_by` and no
  `confirmed_at` of its own.
- It writes only `<W>/proposal.yaml` (C9).
- Plain words (ASD-STE100) and personas, never a real person's name (C11).

## When it cannot do the work

It writes no guess and no default. It writes the result with what stopped it:

- `gathered.json` is missing or is not JSON, or a copy it names is missing: the result lists it
  under `missing`, and no proposal is written.
- The surface rule's copy is missing: the result lists it under `missing`, and no proposal is
  written, because no kind can be checked.
- `current_version` is a number and `current.yaml` is missing: the result lists it under
  `missing`, and no proposal is written.

## Example

A library loan service. Members find and borrow books on a browser page; the library's staff run a
command line each night to send overdue notices. No surfaces are in force. `gathered.json` holds
these project facts: `web/app/routes.ts` serves the search, loan and due-date pages;
`web/styles/tokens.css` holds the library's design tokens; `pyproject.toml` installs the command
`loans` with the subcommand `send-overdue`. Its learnings: the surface rule, the Phoenix memory
learnings for a responsive browser page, design tokens and the accessibility floor, and the
command-line step library. The profile commits to the accessibility level `wcag-2.2-aa`. A member
asked in a business intent for "an app on my phone"; nothing in the code or memory covers it.

- `loans-web`, `web_dashboard`, opened by the library member, who finds a book, borrows it and sees
  when it is due back. Source `project:web/app/routes.ts:4-19`.
  - `p1` one layout that reflows from a phone screen to a desktop screen (the responsive learning,
    lines 14-22).
  - `g1` every screen is built from the library's component set and its design tokens, serves `p1`
    (`project:web/styles/tokens.css:1-40`).
  - `g2` every action is reachable by keyboard and meets the accessibility level, serves
    `profile:accessibility` (the accessibility-floor learning, lines 9-15).
- `loans-cli`, `cli`, opened by the library's staff member, who sends the night's overdue notices.
  Source `project:pyproject.toml:18-20`.
  - `p1` each piece of work runs as one subcommand, and the person answers by typing
    (`project:loans/cli.py:10-31`).
  - `g1` each command prints what it did and how many notices it sent, serves `p1` (the
    command-line step library, lines 5-12).
- Gap: `loans-mobile: a mobile app surface (no kind for it in the surface rule)`, with
  `memory_update: null` and a `to_raise` entry. The other two surfaces go on without it.

Later the staff ask for the overdue command to run from a scheduled job as well. The update run
proposes version 2 with `replaces: 1`, keeps `loans-web` and its parts as they are, adds `p2` to
`loans-cli` (it runs with no person at the terminal, from a schedule) with `status: proposed`, and
writes the change `{what: "added property p2 to loans-cli", replaced: null, why: "the nightly job now
starts the command from the schedule the code adds"}`.

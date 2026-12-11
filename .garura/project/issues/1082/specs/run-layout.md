# /design-architecture and /design-surface — the run's files and contracts (#1082)

Both plays share one shape and one set of scripts, copied byte for byte into each play's `scripts/` folder. Every
script takes `--kind architecture|surfaces`. Conventions as /build-work's run layout: check files carry `ok` and
`problems`; paths by flags; exit 0 ok / 1 a check failed / 2 an error; standard library plus PyYAML (already used by
the copied preflight.py); no script runs an agent. `W = {stm_base}{issue}/context/design-<architecture|surface>/`.

## Where the positions live

| kind | folder | version file | readable copy | in force |
|---|---|---|---|---|
| architecture | `.garura/product/arch/` | `architecture-v<NNN>.yaml` | `architecture-v<NNN>.md` | `_current.yaml` (`version: <NNN>`) |
| surfaces | `.garura/product/ux/` | `surfaces-v<NNN>.yaml` | `surfaces-v<NNN>.md` | `_current.yaml` (`version: <NNN>`) |

A version file is never edited after it is written. Which version is in force lives only in `_current.yaml`.

### architecture-v<NNN>.yaml

```yaml
kind: architecture
version: 2
replaces: 1            # null for the first
date: 2026-12-11
style: { value: "modular monolith", reasons: "...", source: "<source>", confirmed_by: "the architect", confirmed_at: "<UTC>" }
parts:
  - id: web            # short, unique
    job: "serves the booking pages"        # one job, unique across parts
    technology: { product: "Next.js", version: "15.1" }
    reasons: "..."
    source: "<source>"
    confirmed_by: "the architect"
    confirmed_at: "<UTC>"
seams:
  - from: web
    to: api
    crosses: "booking requests as JSON over HTTPS"
    reasons: "..."
    source: "<source>"
    confirmed_by: "the architect"
    confirmed_at: "<UTC>"
gaps:
  - need: "a message queue for reminders"
    memory_update: "mu-..."        # required
changes:               # empty for the first version
  - what: "added part search"
    replaced: null     # or the id/value it replaced
    why: "..."
proposed_not_confirmed:
  - { item: "<part id or seam>", answer: "sent_back|dropped", note: "..." }
```

`<source>` is one of: `project:<repo path>:<start>-<end>` (the project's own code or settings), `memory:<tier>:<path>:<start>-<end>` (from the memory tool's read answer), `update:<mu-id>` (an approved memory update). Nothing else.

A `changes` entry names the item it is about by its key (`part:search`) or its label (`search`, `api->search`, `booking-web/p2`, `style`) in `what` or `replaced`, or by an optional `item: <key>` field.

### surfaces-v<NNN>.yaml

```yaml
kind: surfaces
version: 1
replaces: null
date: 2026-12-11
surfaces:
  - id: booking-web
    kind: web_dashboard          # one of: web_dashboard, server_api, cli, library, service_read_model
    opened_by: "the clinic receptionist"
    does_there: "books and moves appointments"
    reasons: "..."
    source: "<source>"
    confirmed_by: "the product owner"
    confirmed_at: "<UTC>"
    properties:
      - id: p1
        text: "works on a phone screen"
        reasons: "..."; source: "<source>"; confirmed_by: "..."; confirmed_at: "..."
    guidelines:
      - id: g1
        text: "every action reachable by keyboard"
        serves: "p1"             # a property id of this surface, or "profile:<quality level name>"
        reasons: "..."; source: "<source>"; confirmed_by: "..."; confirmed_at: "..."
gaps:
  - need: "a mobile app surface (no kind for it in the surface rule)"   # no prefix: a project-level gap
    memory_update: "mu-..."
  - need: "booking-web: how fast a week view must load"   # "<surface id>: " prefix: this surface's gap
    memory_update: "mu-..."
changes: []
proposed_not_confirmed: []
```

## The run's files (W)

1. `gathered.json` — written by tech-designer: `{ "current_version": <n|null>, "project_facts": [ { "fact", "source" } ], "learnings": [ { "path", "tier", "start", "end", "fits_when" } ], "profile": "<path|null>", "intents": [paths], "memory_updates_raised": [ { "id", "need", "status": "approved|waiting" } ] }`. The agent also copies the version in force to `W/current.yaml`; the scripts read the folder directly.
2. `proposal.yaml` — written by the skill: the full next version as above. A new or changed item carries `status: proposed` instead of `confirmed_by`/`confirmed_at`; an item kept unchanged from the version in force is copied as it is, with its `confirmed_by` and `confirmed_at` and no `status`. Every source is filled or the item moved to `gaps`. The skill may write a top-level `to_raise` list and gaps with `memory_update: null`; the agent raises each update, writes its id on the gap and removes `to_raise` before the check.
3. `proposal-check.json` — `check_proposal.py --kind <k> --proposal W/proposal.yaml --gathered W/gathered.json --current-dir <folder> --repo . --out W/proposal-check.json`. ok when:
   - architecture: parts non-empty; each part has a non-empty, unique `job`; `technology.product` and `technology.version` non-empty, and version holds a digit; every seam names two existing part ids and a non-empty `crosses`; the text says nothing about a slice id (`sl-` or "slice ") as its scope.
   - surfaces: each surface has `kind` in the list, non-empty `opened_by` and `does_there`, at least one property and one guideline (or a gap whose `need` starts with `<surface id>: ` names the missing one); every guideline's `serves` is a property id of the same surface or starts with `profile:`; surface ids, and property and guideline ids per surface, are unique.
   - both: no `to_raise` is left; every item is `status: proposed` or kept (`confirmed_by` and `confirmed_at`, no `status`), and a kept item equals the version in force's item for the same key; every item has `reasons`; every item's `source` matches one of the three forms; a `project:` path exists and holds the lines; a `memory:` source names a `gathered.json` learning's tier and path, with lines inside the learning's; an `update:` id is one of `memory_updates_raised` with `status: approved`; nothing speaks of one slice (`sl-` or "slice "); every gap has a non-empty `memory_update` id that is in `memory_updates_raised` (approved or waiting) and holds no field but `need` and `memory_update`; when a current version exists, `replaces` equals it (else it is null) and every item added, changed or removed since it is named in `changes` with `why`.
   - a `project:` source that contradicts? Not checkable: no rule.
4. `confirmation.json` — `record_confirmation.py --kind <k> --proposal W/proposal.yaml --answers <answers.json> --by "<persona>" --out W/confirmation.json`. The play writes `answers.json` from the person's typed reply: `{ "all": "confirm" }` or `{ "<item key>": "confirm|send_back|drop", ... , "notes": {...} }`. Item keys: `style`, `part:<id>`, `seam:<from>-><to>`, `surface:<id>`, `property:<surface>/<id>`, `guideline:<surface>/<id>`. Only items with `status: proposed` are asked about; `all` sets every proposed item's answer and a named key overrides it; a proposed item with no answer is not confirmed. Writes `{ "ok": true, "by", "at", "proposal_sha256", "answers": {key: answer}, "notes", "confirmed": [keys], "not_confirmed": [keys] }` (`--at` sets the time for tests); ok false only when the answers name a key the proposal does not propose (a key it lacks, or a kept item), give an answer outside the three, or none is given.
5. `write_version.py --kind <k> --proposal W/proposal.yaml --confirmation W/confirmation.json --folder <folder> --date <date> --out W/write.json` — writes the next version file (number = highest version file + 1, `replaces` = the version in force) with the kept items as they are and the confirmed items (each gets `confirmed_by` and `confirmed_at` from the record); a proposed item not confirmed that the version in force holds stays in force as it was; an item whose parent is not in force (a seam's part, a property's or guideline's surface, a guideline's property) stays out; every proposed item not in force goes under `proposed_not_confirmed` (`sent_back` or `dropped`, with a note); a `changes` entry that names only items left out is dropped; renders the `.md` copy (plain Markdown: title, version, replaces, date, a table per section, gaps, changes, proposed-not-confirmed); then writes `_current.yaml`. Refuses (exit 2) to overwrite an existing version file or its `.md`, and refuses a confirmation that is not ok or whose `proposal_sha256` is not the proposal's. When nothing is confirmed, it writes nothing and records `written: false`.
6. `architecture-check.json` / `surfaces-check.json` — `check_version_file.py --kind <k> --folder <folder> [--repo .] --out ...`: the in-force version file passes the same structure rules as the proposal check (a `memory:` or `update:` source by its form only, since `gathered.json` is not read; a `project:` source against `--repo`), every in-force item has `confirmed_by` and `confirmed_at` and no `status`, no gap holds an answer, and when it replaces an earlier version every item added, changed or removed since that version is named in `changes`.
7. `version-check.json` — `check_versions.py --kind <k> --folder <folder> --start-head <sha> --repo . --out ...`: `_current.yaml` names exactly one existing version; every version file and its `.md` copy that exists at `start_head` is byte for byte unchanged now (git show) and none is gone; each version file says its own number and has its `.md` copy; version numbers run 1..n with no hole; each version after the first names the one before as `replaces`; in the in-force version each job (architecture) or each property/guideline id per surface (surfaces) appears once; every `changes` entry has `why`.
8. `scope-check.json` — `check_scope.py --kind <k> --start-head <sha> --repo . --out ...`: every path changed since `start_head` (diff and untracked) is under `<folder>` (by kind, or `--folder`) or `.garura/project/issues/`; HEAD equals `start_head`.

`design_common.py` holds the shared loading, the source-form rule, item keys and the kinds list.

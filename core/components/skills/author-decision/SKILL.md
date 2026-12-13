---
name: author-decision
description: 'Write one decision record (ADR) as Markdown, from the one ADR template (standards/templates/adr.md, read through the context tool), into the project''s ADR folder (docs/adr/NNN-<slug>.md by default). It drafts each technical choice that is hard to undo: a framework, a store, a data shape, a sign-in method, an interface style, a host. Each record names the older ADRs it supersedes or amends (with the part), what it affects, the alternatives weighed and why each lost, and the consequences. It always writes the record as proposed; the command that called it marks it accepted only after a person''s yes. Its bundled scripts/adr.py does the mechanical work: next number, lint, index, overlap candidates, forward pointers and accept. Used by design-tech.'
user-invocable: false
model: opus
allowed-tools: Read, Write, Glob, Grep, Bash
---
Adapted from addyosmani/agent-skills@57d90c8 skills/documentation-and-adrs/SKILL.md (MIT)

# author-decision

An ADR records why a technical choice was made, so nobody argues it again six months later and
no agent quietly reverses it. This skill writes one ADR per decision that would be expensive to
reverse: choosing a framework, library or major dependency; a data model or schema; a sign-in
method; an interface style; a build tool or host. A choice that is cheap to change later does
not get an ADR; it is one line in the design.

You draft; you never accept. Every record you write says `Proposed`. The command that called
you (`design-tech`) shows the record to the person and, after their explicit yes, runs
`adr.py accept`.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `issue` | yes | The issue the run works on, for the context tool |
| `decision` | yes | What is decided, in one sentence, and where it was decided (the run and the issue) |
| `reasons` | yes | The forces: the product rules, sources and constraints that push the choice, each with its citation (a product page and line, an official documentation URL, or `UNVERIFIED`) |
| `alternatives` | yes | Each option weighed, with what it would have given and why it lost |
| `affects` | yes | The files, folders, interfaces and checks the choice shapes |
| `adr_dir` | no | The project's ADR folder. Default `docs/adr/` |
| `points` | no | Things found on the way that the person who accepts must know, each with its five parts |

## Process

1. **Read the template through the context tool**, never by its path (the guide is
   `.claude/rules/garura-context.md`):

   ```
   python3 .garura/core/tools/context/context.py read --issue <issue> --path standards/templates/adr.md
   ```

   It gives the fields, their rules and the Markdown shape. An answer with `"ok": false` stops
   the skill: say so and write nothing.
2. **Match the convention that is there.** Look in the project for ADRs already written (`adr_dir`,
   then `docs/decisions/`, `doc/adr/`, any `NNN-*.md` beside an `_index.md`). When the project
   already keeps ADRs somewhere, write into that folder and continue its numbering; never start a
   second scheme. When two folders both look like the ADR home, do not pick one: hand the
   conflict back to the command as an open question. With no ADRs at all, use `docs/adr/`.
3. **Take the next number** with `python3 .claude/skills/author-decision/scripts/adr.py number --dir <adr_dir>`.
4. **Write the title as a statement** of what is decided ("Keep appointments in PostgreSQL 16",
   not "Database").
5. **Write Context, Decision, Consequences and Alternatives Considered** in plain words a
   stranger reads cold:
   - Context says why a decision is needed now, with the product rules and limits that force it,
     each cited.
   - Decision says what is chosen, with its version and the official page that backs it, or
     `UNVERIFIED`. Number the parts when there are several.
   - Consequences name what gets harder or riskier, not only what improves.
   - Each alternative says what it would have given and why it lost. An alternative with no
     reason is not finished.
6. **Fill the header** from the template: `**Status:** Proposed`, the date, the level (`product`
   for a whole-product choice, `capability` or `feature` when it serves one part, with that
   page as the node), `**Decided by:** — (proposed; the person who accepts it signs here)`,
   `**Decided in:**` the issue and the run, `**Affects:**`, `**ICE impact:**` and
   `**Business intent check:**`. A technical choice changes no business intent, so the check is
   `none`. If you find the choice cannot work without changing what `product/` says, write
   `instance — <what would change>`: the command takes it to the person and never applies it.
7. **Find what it overlaps.** Run `adr.py overlaps --adr <draft> --dir <adr_dir>`. Read each
   candidate. When the new decision replaces one in full or in part, add a `**Supersedes:**` or
   `**Amends:**` line with the part. Never edit the older ADR: its forward pointer is written by
   the command, after acceptance, with `adr.py pointer`.
8. **Write "For the Person Who Accepts This"** when `points` holds any: one `###` point each,
   with its five parts (what and where, what is wrong or worth knowing, why it matters, what
   this decision does, what you decide). Give the detail itself, never a summary.
9. **Lint your draft** with `adr.py lint --adr <draft>` and fix every problem it names. Never hand
   back a record that fails the lint.

## Output

The ADR file at `<adr_dir>/NNN-<slug>.md`, and this to the command:

```yaml
adr: <path>
number: "NNN"
title: <the title>
supersedes_or_amends: [{adr: "MMM", kind: superseded | amended, part: <the part>}]
business_intent_check: none | instance
open: [<a convention conflict, or anything you could not settle>]
```

## Scripts

`scripts/adr.py` (tests: `scripts/test_adr.py`) is mechanical: no git, no network, no model.
This skill runs `number`, `overlaps` and `lint`. The command runs `accept`, `pointer` and
`index`, and only after a person's yes.

| Command | What it does |
|---------|--------------|
| `number --dir <adr_dir>` | the next free ADR number |
| `lint --adr <file>` | checks a record against the template |
| `index --dir <adr_dir> --out <adr_dir>/_index.md` | writes the ADR index |
| `overlaps --adr <new> --dir <adr_dir>` | older ADRs it may supersede or amend: candidates to judge |
| `pointer --older <f> --newer <f> --kind amended\|superseded [--what <part>]` | the forward pointer on an older ADR, the only edit an accepted ADR ever gets |
| `accept --adr <f> --by <person> --date <d>` | proposed to accepted, naming the person |

## Constraints

- **Draft only, always proposed.** Only a person accepts.
- **Old ADRs are never edited** by this skill. Old ADRs are never deleted either: they hold
  the history.
- **Never change `product/`.** A choice that needs the product to change is an open question for
  the person.
- **About 350 words** for an ADR of a product: the decision, its reasons and why each alternative lost.
  design-tech's check warns over that and fails over 437. Point to the design for the rest.
- **Plain words.** Written for the person who reads it cold.

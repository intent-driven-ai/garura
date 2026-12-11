---
name: author-work-design
description: Write the design of the work gathered under one plan item, for /build-work — the run's one design.md, with one section for each story, chore and spike of the gathered tree. Each section has a technical part (the components, classes, functions, data model, interfaces, libraries, reusable patterns and files, and the service each component runs in) drawn as diagrams in the project's design style (Mermaid by default) with plain text beside them, a surface part that says what a person or system sees and does on the slice's one surface, with each screen as a Markdown wireframe (or the line "No surface:" with the reason), the choices each with its source and the other ways weighed, and the gaps each named for the capability that owns it. Sample code only when the sample-code setting is on. It reads only the builder's parts, each story's collected context, and the project's standards, settings and code that its agent hands it as files; never the test writer's part, the harness, the evals folder, the hidden file or an ICE page. It follows the project's architecture, surfaces, deployment design and environments and never changes them. Fix mode rewrites only the parts the play's design check names; change mode draws the design again with the technical lead's change. Generative artifact production for /build-work, through tech-designer. Use when /build-work needs the design of the gathered work written, fixed or drawn again.
user-invocable: false
model: opus
allowed-tools: Read, Write, Glob, Grep
---

# author-work-design

Before any test or code is written, every story, chore and spike under the item the technical
lead named gets one design. The design is the input for writing the code: the builder builds from
it, and the test writer reads its interfaces. A CTO who is not hands-on reads it from its
diagrams. The technical lead confirms it before anything is built.

This skill writes the design. Its agent, tech-designer, collects each story's context through the
memory tool before it, and hands this skill files. The play's `check_design.py` checks the design
after it, and the play stops for the technical lead's answer. This skill never calls the memory
tool and never reads a file its agent did not name.

## Input

`<W>` is the run's working folder, `.garura/project/issues/<issue>/context/build-work/`.

| Field | Required | Meaning |
|-------|----------|---------|
| `tree` | yes | `<W>/tree.json`: the named item and every item under it (`id`, `kind`, `title`, `status`, `parent`). Design every item whose kind is story, chore or spike, and nothing else |
| `builder_parts` | yes | `<W>/parts/builder/`: one file for each item. A story's file holds its goals, its limits and its Context guidance; a chore's or spike's file holds its text |
| `context` | yes | `<W>/context/`: one file for each story, each part with its `Source:` line, or an `Open:` line |
| `standards` | yes | The files the agent copied into short-term memory for the project's architecture with its technology, the slice's declared surface with its properties, guidelines and design system, the approved deployment design (services, container platform, cloud) and the environments. A standard the project does not have yet is named in this list as missing |
| `code` | no | Paths of the project's own code the agent named as the place the work touches: the components, classes, functions, data and patterns already there |
| `settings` | yes | `design_style` (`mermaid` unless the project set another), `screen_design` (`markdown-wireframes` unless the project set another), `sample_code` (`on` or `off`, `off` unless the project set it) |
| `problems` | no | Fix mode: the `problems` of `<W>/design-check.json` |
| `change` | no | Change mode: the technical lead's words when they sent the design back |
| `out` | yes | `<W>/design.md` |

## Process

1. **Read only what the agent named.** Read `tree.json`, the builder parts, the context files, the
   standards and the code paths. Never open `<W>/parts/tests/`, `<W>/harness.json`, `<W>/check/`,
   a plan's `evals/` folder, a hidden file (`failure-and-recovery`) or an ICE page (`ice.md`). A
   path in the inputs that names one of them is not read; say so in the result (see "When it
   cannot do the work").
2. **List the items to design.** Every item in `tree.json` whose kind is story, chore or spike, in
   the tree's order. An epic or a Feature issue is not designed on its own: its stories are. A bug
   is not designed: name it in its parent story's Technical text as "Bug #<id> is left to Fix
   defects test first", with no fix.
3. **Reuse first.** For each item, look in the `code` paths for a component, class, function or
   pattern that does the job. Reuse or extend it before you name a new one, and name its file.
4. **Write the technical part** (`### Technical`) for each item:
   - the components, each with its one job, and the classes and functions inside them, each with
     its job and how it is called;
   - the data model: what the work keeps, its fields and how they relate, in the data store the
     architecture names;
   - the interfaces: what each component offers the others (functions, endpoints, messages), with
     their names and their inputs and outputs. The test writer writes its tests to these names, so
     give each one an exact name;
   - the libraries, each with its version and why, inside the technology the architecture names;
   - the reusable patterns, the project's own first, and each file the work adds or changes;
   - where each component runs: a service the deployment design names.
   Draw it as diagrams in the design style: with `mermaid`, at least one fenced ```` ```mermaid ````
   block (a component diagram, and a class or sequence diagram where it helps). Put two or three
   plain sentences beside each diagram that say what it shows. A reader who is not hands-on must
   be able to name each component and its job from the diagram and its text alone.
5. **Write the surface part** (`### Surface`) for each item, on the one surface the slice names in
   the standards, and on no other kind of surface:
   - a command line: the command, what it prints, and how a person answers;
   - a browser page or a mobile app: each screen, the flow through the screens, and the states
     each screen holds (empty, loading, error, done). With `markdown-wireframes`, show each screen
     as a wireframe in a fenced ```` ```text ```` block, built from the design system the surface
     names;
   - an endpoint: what it takes and what it gives back.
   An item with nothing on the surface gets the one line `No surface: <reason>` (for example "No
   surface: it only tidies the store's files"). Never leave the part empty.
6. **Write the choices** (`### Choices`). Each choice is one bullet:
   `- <choice> — source: <source> — other ways weighed: <way> (lost because <why>); ...`.
   A source is a file of the project (`project:<path>`), a memory file the context names
   (`<tier>:<path>:<lines>`) or an approved memory update (`memory update <mu-id>`). A choice that
   nothing in the inputs answers is not made: write
   `- <choice> — source: open, no tier answers — other ways weighed: none chosen`, and list it in
   the result so the agent raises a memory update. Never fill it with a default or with what you
   know yourself.
7. **Write the gaps** (`### Gaps`). A need the project's standards do not cover is one bullet,
   `- <need> — for <capability that owns it>; meanwhile: <what the design chose and its source>`.
   For example a new data store is a gap for "Design the technology and architecture", a new
   service for "Deployment design", a new screen kind for "Manage surfaces". With no gap, write
   `none`. A gap never stops the design and never changes the standard.
8. **Sample code** (`### Sample code`) only when `sample_code` is `on`: the shape of a component,
   class, function or pattern, in the project's language. It is never a test. When the setting is
   `off`, write no such section.
9. **Write `design.md`.** A title line `# Design — <root id> <root title>`, then one section per
   item in the tree's order: `## <id> — <title>`, then `### Technical`, `### Surface`,
   `### Choices`, `### Gaps`, and `### Sample code` only when the setting is on.
10. **Search what you wrote** before you hand it on. Take out any story expectation, test, eval,
    success scenario, failure condition, Gherkin line (a line that starts with Given, When or Then),
    and any name of the evals folder, the hidden file or an ICE page.
11. **Fix mode.** Rewrite only the sections the problems name, and keep every other section as it
    is. **Change mode.** Draw again what the technical lead's change names, keep the rest, and
    keep every choice's source.

## Output

`<W>/design.md`, and a result for the agent:

```json
{"design": "<W>/design.md",
 "items": ["1201", "1202", "1203"],
 "bugs_left": ["1204"],
 "open_choices": [{"item": "1201", "need": "How long an unpaid booking is held"}],
 "gaps": [{"item": "1202", "need": "A text message service", "for": "Deployment design"}],
 "refused_inputs": []}
```

The agent raises a memory update for each open choice, and writes its id into the choice's
`source:` before the play's check runs.

## Rules

- Only the builder's side (C4, C9, F2, F4). The design starts from the builder's parts and the
  collected context. It never reads the test writer's part, the harness, the check's records, the
  evals folder, the hidden file or an ICE page, and it holds no expectation, test, eval, success
  scenario or failure condition, because the design reaches the builder.
- The whole tree and nothing else (C4, F4). Every story, chore and spike under the named item has a
  section; no section is for an item outside the tree.
- Both parts for every item (C4, F4). A technical part drawn as diagrams in the design style, and a
  surface part, or the line `No surface: <reason>`.
- The project's standards bind the design (C5, F5). Libraries and data stay inside the technology
  and the data store the architecture names; each component runs in a service the deployment
  design names; the surface part keeps to the declared surface and its design system. The design
  never changes a standard. A need they do not cover is a gap for the capability that owns it, and
  the design goes on.
- Every choice has a source and the other ways weighed (C5, F5). A source is the project's code,
  memory the context names, or an approved memory update. Nothing comes from what the model knows
  by itself. A choice with no source stays open, with no default (C3, F3).
- Sample code only when the setting is on (C4).
- The design is a draft until the technical lead confirms it (C6). This skill writes no test and no
  code.
- Plain words (ASD-STE100) and personas, never a real person's name (C15).

## When it cannot do the work

It writes no guess and no default. It writes the result with what stopped it, and writes
`design.md` only for the items it could design:

- A required input is missing or empty (no `tree.json`, no builder part for an item, no
  architecture in `standards`): the result lists it under `missing` and the item stays out of the
  design. The play's design check then names the item as not designed.
- An input path names the test writer's part, the harness, the check's records, the evals folder,
  the hidden file or an ICE page: the skill does not open it, and lists it under `refused_inputs`.
- The slice names no surface, or `screen_design` asks for a prototype and the surface names no
  design system: the item's Surface part says `Open: <what is missing>`, and the result lists it
  under `open_choices`.
- A design style the inputs do not describe: the result lists it under `missing`, and the
  technical part is not drawn in a style the skill made up.

## Example

A clinic's booking page. The plan item is an epic with one story, "A patient books a free slot",
and one chore, "Move the old slot records to the new table". The architecture names a web app and
one relational data store; the deployment design runs one web service; the surface is a browser
page with the clinic's design system; sample code is off.

- Story section. Technical: a `SlotBook` component beside the clinic's existing `Calendar`
  component (reused, `project:src/calendar/calendar.ts`), with the function
  `bookSlot(slotId, patientPhone)`; a new `booking` table with `slot_id`, `phone`, `made_at`; all
  of it in the one web service. A Mermaid component diagram and a sequence diagram, each with two
  plain sentences. Surface: three wireframes — pick a doctor, pick a free slot, give a phone
  number — each with its empty, loading, error and done states. Choices: "keep bookings in the
  existing data store — source: project:docs/architecture.md — other ways weighed: a separate
  booking store (lost because the architecture names one store)". One open choice: "How long an
  unpaid booking is held — source: open, no tier answers". Gaps: none.
- Chore section. Technical: one data-move step and its diagram. Surface: `No surface: it only
  moves stored records.`
- No sample code section, no test, no eval name.

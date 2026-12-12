---
id: review/context
title: "Reviewing context (knowledge, standards, schemas, templates)"
conditions:
  recognises: "the PR changes the long-term context the agents read"
  signals: ["core/components/context/**", "knowledge shelves, standards rules, schemas, templates", "CONSTRAINTS.md"]
provenance: "seeded:#443; renamed from memory:#1084"
---

# Reviewing context (knowledge, standards, schemas, templates)

## Topic
How to review the long-term context the agents read: knowledge shelves, standards rules,
schemas and templates under `context/` (called memory before ADR 076).

## Recognise
The diff changes a knowledge shelf (`knowledge/**`), a standards rule (`standards/rules/**`), a
schema or a template. These shape what every agent believes, so they get the same depth as
harness code. A change to the project's `CONSTRAINTS.md` is reviewed here too, with the weakening
guard of `standards/rules/quality-floor.md`.

## Treatment
- **Reviewer:** a person (the design) and the tool (conformance).
- **Layers:** Layer 1 **and** Layer 2.
- **Linter (Layer 1):** path, cross-reference and structure checks: each shelf file follows its
  shape (`_TEMPLATE.md` for a learning; an adapted practice file starts with its `Adapted from …`
  line); every file a page names exists; every file is listed in its shelf's `_index.md`; an
  adapted file is listed in `THIRD_PARTY_NOTICES.md`. **Gap:** no installed tool checks context
  integrity yet. Until one is built, the reviewer does these checks by reading the changed files,
  and cites each check.
- **Design-grounding (Layer 2):** **yes.** Rebuild what the context is *for* and how a shelf is
  shaped from **committed** sources — `knowledge/_DESIGN.md`, `knowledge/_index.md`,
  `knowledge/_TEMPLATE.md`, the standards' `_index.md` files and the command standard — never from
  the branch's new text. Then check the changed context against them: is a learning truly
  conditional, does it earn its shelf, does it repeat or contradict an existing file, does a rule
  name a part that no longer exists, does the severity taxonomy stay mechanical.
- **Rubric:** the change fits the shelf's purpose, follows its shape, resolves every pointer, and
  neither repeats nor contradicts existing context.

## Rationale
Context is read by every agent; a wrong or self-justifying entry spreads silently. Grounding "what
good context looks like" in the committed design, not in the new entry, stops a bad file from
justifying itself.

## Provenance
seeded #443, adapted from the PR Review Approach spec (category D); renamed from memory under
#1084 (ADR 076).

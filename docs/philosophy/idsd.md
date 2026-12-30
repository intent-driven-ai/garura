# IDSD — Intent-Driven Software Development

> **Note (2026-12-12):** this page describes IDSD v4, the shape Garura's product model takes since
> ADR 075. The earlier IDSD (a separate ICE page per part, a spine and an ontology, five loops,
> plans and slices) was replaced, together with the plays, loops and compiler that carried it, by 11
> hand-written commands (ADR 072, ADR 073, ADR 074). Git keeps the earlier version of this page.

> **Scope**: Garura Methodology
> **Status**: Active
> **Last Updated**: 2026-12-12
> **Foundation**: [Intent](./intent.md) and [IDD](./intent-driven-development.md)

## What IDSD is

IDSD is how a team keeps what a person asked for true, from the first brief to merged code, when
coding agents do most of the work. IDD gives the principles of working from intent; IDSD is the
system that follows them when building software, and Garura's 11 commands are where it runs.

Its centre is a **product model**: a small set of plain files that says what the product must do
and for whom, never how to build it. A product owner reads it and trusts it as the record of what
they asked. A builder starts from it without asking again.

## Why v4

On 2026-12-12 four versions of a hand-written IDSD skill were tested against Garura's earlier
specify plays and against a widely used spec command, on two briefs from different fields, each
followed by a change of mind. Two blind judges ranked every output on whether a product owner can
trust it (TRUST) and whether a coding agent can build from it (BUILD). IDSD v4 ranked first on
TRUST in 3 of 4 judgments, and, with a light technical design step after it, first on BUILD in 4 of
4 ([findings](../evals/bakeoff/findings-2026-12-12.md)). Each change from v1 to v4 fixed something
a judge found:

| Change | What the judges found |
|--------|-----------------------|
| Trace or label | Invented numbers were stated as fact |
| A stated decision supersedes | Every system still told a builder to charge a fee the change had dropped |
| The ICE moves inside the feature page | Separate ICE pages repeated the acceptance criteria and cost reading time |
| Only what was asked | Whole features appeared that nobody asked for |
| `DATA.md` and an Actions table | A builder still had to ask about sign-in and limits |

## The model

`specify-product` writes the model under `<product>`:

| File | What it holds |
|------|---------------|
| `README.md` | The intents, the tree of parts, the people, the rules for the whole product (said once), the decisions, what was "not asked for, may be needed", and the open questions |
| `sources/` | What the person gave, byte for byte. New ones are kept with their issue, in `context/sources/` |
| a page per **business intent** | The outcome, why it matters, who asks for it (a persona), a measurable proof it is met, what must not happen, its stage, and the source lines it came from |
| a page per **domain** | The field the product works in |
| a page per **capability**, with its **Actions table** | Each action: who does it, what they give, what they get back, and when it is refused, with the exact message |
| a page per **feature** | One thing a person does, with its own Intent, Context and Expectation |
| `DATA.md` | Each thing the product keeps, its facts, its states and who changes them |
| `ASSUMPTIONS.md`, `QUESTIONS.md` | Each assumption tag and what it assumes; each open question with a proposed answer |
| `_index.yaml` | Every part, its parent, the intents it serves and its stage |

## A feature holds its own ICE

ICE (Intent, Context, Expectation) is the shape of a piece of work an agent can act on. In v4 it
lives inside the feature page, not on a page of its own:

- **Intent** — one sentence: what the feature achieves for the person, and the limit it keeps.
  Exactly one goal; a title that needs "and" is two features.
- **Context** — who acts and how they prove who they are, what the feature depends on, what to read
  first, and what is out of scope. Context is what to understand, never how to build.
- **Expectation** — what the person sees and enters, each refusal and its message, what the
  product keeps and sends, the rules, at most five acceptance criteria (Given / When / Then), at
  least two "Must never" lines, and one concrete example.

Each acceptance criterion and "Must never" line has an id (`<feature-id>/criterion-<n>`,
`<feature-id>/never-<n>`). The tests, the hidden eval and every verdict use it, so a failure always
points back to the line a person agreed to. There is no "Done means: all criteria pass" line: it
adds nothing.

## Four rules

1. **Trace or label.** Every rule, number and limit cites the source line that says it, or carries
   an assumption tag such as `(A7)`. A citation must point to a line that really says it.
2. **A stated decision supersedes.** When the person states a decision, each part it replaces
   shrinks to a stub of at most five lines naming what replaced it and why, and every page that
   still states the old rule is rewritten. No live page keeps a rule the person dropped.
3. **Only what was asked.** A feature is written only when a source asks for it or a stated need
   cannot work without it. Anything else goes in the README under "Not asked for, may be needed".
4. **What, never how.** No page names a technology, a framework, a vendor, a database or an
   endpoint. Those belong to the technical design.

## Two kinds of intent

IDSD keeps two intents apart:

- **The business intent** is what a person wants from the product. It lives in the product model,
  and changes whenever the person changes their mind.
- **The command intent** is what each Garura command must do and never do, written once by
  Garura's authors in the command's `reference/ice.md`. A person using Garura never writes it.

The builder works from the business intent through the feature pages and the technical design; the
command intent keeps each step of that work honest.

## How the model is checked and confirmed

- A script checks the shape of every page until it is clean.
- At `standard`, and twice at `deep` (`checks.fresh-review`), a fresh-eyes reviewer, who never sees the author's
  reasoning, compares the model with its sources
  and lists every line reflected nowhere, every number that differs, and every replaced rule still
  stated.
- The person is asked once, with every open question and a proposed answer for each.
- A part moves from `proposed` to `confirmed` only on the person's explicit yes. Agents build only
  from what the person confirmed.

## How the model carries into the work

| Step | What it takes from the model |
|------|------------------------------|
| `design-ux` | Every live feature becomes a flow; every refusal message appears word for word in an error state |
| `design-tech` | Every Actions row gets an interface and every refusal one error code; every thing in `DATA.md` gets storage |
| `shape-work` | Every acceptance criterion and "Must never" line is covered by a task; each becomes a scenario of the hidden eval |
| `build-work`, `fix-work` | Tests are named by criterion id; the builder reads the feature pages, never the tests |
| `review-work`, `validate-work` | A criterion no test checks, or an eval scenario that fails, is named by its id |

## Related

- [Intent](./intent.md) — what an intent is, and how it differs from a spec
- [IDD](./intent-driven-development.md) — the principles behind IDSD
- [Commands](../components/commands.md) — the 11 commands that run IDSD
- ADR 075 — the product model takes the IDSD v4 shape
- `standards/rules/feature-page.md` in Phoenix context — the rule for a feature page
- `core/grounding/glossary.md` — what each word means

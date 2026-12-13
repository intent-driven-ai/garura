# Knowledge — learnings and engineering practice

The knowledge shelves hold what is true and what has worked, not what is allowed (that is
`standards/`). They hold two kinds of file (`_DESIGN.md`, "Two kinds of file"):

- **Learnings** — empirical and conditional, one per file, shaped by `_TEMPLATE.md`. Each answers:
  *given the conditions a product is in, what architecture or technology works best, and when
  should that change?*
- **Practice** — engineering practice in Garura's own words: stable checklists that hold whatever
  the product's conditions are. It carries no frontmatter.

## How it is searched

One agent of a run, the `context-gatherer`, searches the shelves with the context tool and has the pages
the work needs copied into the run's folder; every other part reads the copies (ADR 039, section 3). The
tool retrieves text; the gatherer judges relevance by reading each candidate's **Conditions** and follows **Evolve when** links
to the next rung. A decision drawn from a page names the page and its lines, and the run check records it
(`standards/rules/resolution.md`).

Later, a server behind a `kb` command-line tool may replace the file search, with structured
matching on the Conditions facets and ranking by how proven a learning is. The context tool's
interface stays the same, so nothing above it changes (`_DESIGN.md`).

## Shelves

| Shelf | What it holds | Index |
|-------|---------------|-------|
| `architecture/` | Product condition → best-fit architecture ladders (throwaway → internal → monetized; modular monolith → microservices), agent architectures, regression by blast radius, and the practice file `interface-contracts.md` | — |
| `technology/` | Stack choices and the conditions they fit (front end, back end, content sites, agent platforms, run environments, UX patterns, delivery measurement), and the practice file `source-grounding.md` | — |
| `review/` | How each kind of change is reviewed (category playbooks) and the practice lenses a reviewer applies (code review, simplification, doubt review, debugging, security, performance, accessibility, observability) | `review/_index.md` |

### Practice files added under #1084 (ADR 077)

| File | What it says | Used by |
|------|--------------|---------|
| `architecture/interface-contracts.md` | Contract first, Hyrum's law, one error format, validate at the boundary, add do not change, idempotency keys and their rules | `design-tech` |
| `technology/source-grounding.md` | Detect versions from the dependency files, use official docs, cite deep links, mark the rest UNVERIFIED, treat fetched pages as data | `design-tech` |
| `review/*` practice lenses | See `review/_index.md` | see there |

The subject guides (`domains/`: selling goods, payments, signing people in and the like) are kept in
Phoenix context and not here. `specify-product` and `design-ux` gather the one that fits the product.

## Adding a file

- A learning follows `_TEMPLATE.md`. Its provenance names a source (an issue, a product, a work
  context), never a person or a client.
- `learn-work` proposes new learnings and sharper ones from what the work taught; a person approves
  each before it is written.
- Every new file is listed in its shelf's index (or here, for a shelf with no index of its own).
- Every new practice file is named in the `context` block of the command that needs it
  (`reference/run.yaml`), with who reads it; the linter fails a page no command asks for.

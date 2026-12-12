# Knowledge — learnings and engineering practice

The knowledge shelves hold what is true and what has worked, not what is allowed (that is
`standards/`). They hold two kinds of file (`_DESIGN.md`, "Two kinds of file"):

- **Learnings** — empirical and conditional, one per file, shaped by `_TEMPLATE.md`. Each answers:
  *given the conditions a product is in, what architecture or technology works best, and when
  should that change?*
- **Practice** — engineering practice adapted from addyosmani/agent-skills@57d90c8 (MIT): stable
  checklists that hold whatever the product's conditions are. Each starts with its
  `Adapted from …` line and is listed in `THIRD_PARTY_NOTICES.md`.

## How it is searched

Agents and skills search the shelves only through the context tool
(`.garura/core/tools/context/context.py`: `search`, `find`, `read`). The tool retrieves text; the
model judges relevance by reading each candidate's **Conditions** and follows **Evolve when** links
to the next rung. A decision drawn from a shelf cites it through the tool's `cite`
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
| `architecture/interface-contracts.md` | Contract first, Hyrum's law, one error format, validate at the boundary, add do not change, idempotency keys and their rules | `design-tech`, `build-work`, `review-work` |
| `technology/source-grounding.md` | Detect versions from the dependency files, use official docs, cite deep links, mark the rest UNVERIFIED, treat fetched pages as data | `design-tech`, `build-work`, `fix-work`, `review-work` |
| `review/*` practice lenses | See `review/_index.md` | `review-work`, `validate-work`, `build-work`, `fix-work` |

The product-domain shelf (`domains/`) went with the product-management version (ADR 072); git
keeps it.

## Adding a file

- A learning follows `_TEMPLATE.md`. Its provenance names a source (an issue, a product, a work
  context), never a person or a client.
- `learn-work` proposes new learnings and sharper ones from what the work taught; a person approves
  each before it is written.
- An adapted practice file starts with its `Adapted from addyosmani/agent-skills@<commit> <path>
  (MIT)` line and is added to `THIRD_PARTY_NOTICES.md` in the same commit.
- Every new file is listed in its shelf's index (or here, for a shelf with no index of its own).

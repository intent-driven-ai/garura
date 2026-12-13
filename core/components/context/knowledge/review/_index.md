# Review knowledge — how each kind of change is reviewed, and what each lens checks

This shelf is what the reviewers of `review-work` and the auditors of `validate-work` read, as copies
gathered for the run, to learn how a change is reviewed. The commands hold no category list and no review treatment of their own: the gatherer works out what kinds of work a change holds, and adds the matching files here to the ones each
run always has.

Two kinds of file live on this shelf:

- **Category playbooks** — for one kind of work (code, tests, docs, ADRs, harness, context,
  config maps): who reviews it, which review layers apply, which linter runs, and whether
  design-grounding is needed.
- **Practice lenses** — the engineering practice a reviewer applies, written in
  Garura's own words: the five-question code review,
  security, performance, accessibility, observability, simplification, debugging, and the doubt
  review. Each lens is run by a reviewer agent that works in a fresh context with a "Never
  receives" list (command standard, rule 3).

## The two review layers

A playbook says which of the two layers apply to its category.

- **Layer 1 — linters.** Mechanical checks that are true or false without judgement: structure,
  schema, spelling, dead links, language lint, paths that exist.
- **Layer 2 — design-grounding and conformance.** For categories that carry design only. The
  reviewer rebuilds the design's principles **from committed or outside sources** (the base branch,
  ADRs, context), never from the branch's own new content, and then checks the changed files
  against them. This breaks the circle of "the branch agrees with itself".

A PR rarely holds every category, and a category rarely needs every layer. The review runs only
what applies; a category that is absent is skipped, which is the normal path.

## Category playbooks

The reviewer is not limited to this list: it works out categories from the actual diff, and a new
category gets a new playbook.

| Category | What it is | Playbook |
|---|---|---|
| Decision records | ADRs | [adrs.md](adrs.md) |
| Documentation | Prose for people | [docs.md](docs.md) |
| Harness | Commands, skills, agents, grounding | [harness.md](harness.md) |
| Context | The knowledge, standards, schemas and templates agents read | [context.md](context.md) |
| Executable code | Real source (py, js, ts, …) | [code.md](code.md) |
| Config maps | Files that wire the system together by path | [config-maps.md](config-maps.md) |
| Tests | Automated tests | [tests.md](tests.md) |

## Practice lenses

| Lens | What a reviewer checks | File | Used by |
|---|---|---|---|
| Code review | correctness, readability, architecture, security and performance; findings labelled Critical, Required, Optional or Nit with file and line; the author's how it was checked | [code-review.md](code-review.md) | `review-work` |
| Simplification | the same behaviour in simpler code; Chesterton's fence; one change at a time | [simplification.md](simplification.md) | `build-work`, `fix-work` |
| Doubt review | a claim tested by a reviewer who sees the work and its contract, never the reasoning | [doubt-review.md](doubt-review.md) | the fresh-eyes reviewer of `specify-product`, `design-ux`, `design-tech` and `shape-work`, and of `build-work` and `fix-work` before risky work |
| Debugging | reproduce, find the cause, fix it, guard it with a test | [debugging.md](debugging.md) | `fix-work` |
| Security | input, secrets, sign-in and access, dependencies, untrusted content | [security.md](security.md) | `review-work`, `validate-work` |
| Performance | measure first; budgets for a web page, an API response, start-up time and a batch job | [performance.md](performance.md) | `review-work`, `validate-work` |
| Accessibility | the review checklist on top of the accessibility floor | [accessibility.md](accessibility.md) | `design-ux`, `validate-work` |
| Observability | logs, metrics, traces and alerts a person can act on | [observability.md](observability.md) | `design-tech` ("Watching it run"), `build-work`, `review-work` |

## How a playbook is shaped

Each playbook follows the knowledge-shelf template, with review facets:

- **frontmatter `conditions`** — the signals that suggest the category is present (path and
  content hints). They guide the reviewer; they never decide the category mechanically.
- **Reviewer** — a person, the tool, or both.
- **Layers** — which of Layer 1 and Layer 2 run.
- **Linter** — the concrete mechanical check (an existing tool, or a named gap).
- **Design-grounding** — yes or no, and where the principles come from when yes.
- **Rubric** — what "right" means for the category.

A practice lens has no frontmatter. It gives when it applies, the checklist, and how severe each kind of finding is.

## Provenance

Category playbooks seeded #443 from the PR Review Approach spec, adapted to Garura's structure.
Practice lenses added under #1084 (ADR 077). The shelf grows as the work teaches us something;
`learn-work` proposes new files and sharper ones, and a person approves each.

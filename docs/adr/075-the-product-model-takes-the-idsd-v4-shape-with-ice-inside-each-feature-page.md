# ADR 075 — The Product Model Takes the IDSD v4 Shape, With the ICE Inside Each Feature Page

**Status:** Accepted
**Date:** 2026-12-14
**Level:** framework
**Decided by:** the product owner, who accepted the proposal · **Decided in:** #1084 (rewrite of Garura into 11 commands)
**Supersedes:** ADR 047 (in full) · ADR 070 (in full) · ADR 026 (in part — the keyed persist scripts, the containment split between per-node pages and shared files, and the scoped-diff guard; a command still writes the model directly, with no draft folder)
**Amends:** ADR 027 — "ICE is the IDSD model": the ICE of a feature is three sections inside its page, not a node of its own · ADR 031 — §1 and §3: a feature's ICE is written on its page, under its capability · ADR 033 — §2, §5, §6 and §7: approval is the page's `Stage:` line (proposed, confirmed, superseded, dropped), set by `specify-product` after the person's yes, with no fingerprint and no review tool; §3, agents build only from confirmed pieces, stands
**Affects:** the product model's files (`.garura/product/product-os/` in Garura's own repo); `core/components/context/standards/schemas/product-os/` (`ontology.md`, `spine.yaml`, `ice.yaml`, `product-profile.yaml`, `slice.yaml`, `epic.yaml`); `core/components/context/standards/templates/product-ontology.md`; the new `specify-product` command; `docs/philosophy/idsd.md`; `core/grounding/glossary.md`
**ICE impact:** Product ICE moves from separate `ice.md` nodes into each feature page's Intent, Context and Expectation sections. Agent intents of commands are unchanged by this ADR (ADR 074 covers them).
**Business intent check:** kind — the Business Intent kind changes: its fields become outcome, why, asked by, measurable proof, must not, stage and source lines. No person's business intent changes.
**Related:** ADR 072, ADR 073, ADR 074, ADR 031, ADR 048, #1084

## Context

The bake-off of 2026-12-12 tested four versions of a hand-written IDSD skill against Garura's specify plays and the reference `/spec` (`docs/evals/bakeoff/findings-2026-12-12.md`, §1 and §2). Version 4 ranked first on TRUST in 3 of 4 judgments; with a light design step it ranked first on BUILD in 4 of 4. Each change from v1 to v4 fixed a finding the blind judges made:

- invented numbers stated as fact, fixed by trace-or-label;
- every system still told a builder to charge a fee the change had dropped, fixed by supersede with a stub and a rewrite of every page;
- separate ICE pages that repeated the acceptance criteria (2,619 words, 16 of 19 pages saying "Done means: all pass"), fixed by moving the ICE inside the feature page;
- whole features nobody asked for, fixed by "only what was asked";
- a builder who had to ask about sign-in and file limits, fixed by DATA.md and an Actions table.

Findings §3 concludes that the light model is what won TRUST, and the product owner chose to carry it.

## Decision

### 1. The shape of the model

The model holds, as files: a README (intents, tree, people, product-wide rules, decisions, "not asked for, may be needed", open questions); the sources, byte for byte; one page per business intent; one page per domain and per capability, each capability with an **Actions** table (action, who, gives, gets back, refused when and the message); one page per feature; `DATA.md` (each thing kept, its facts, its states and who changes them); `ASSUMPTIONS.md`; `QUESTIONS.md`; and `_index.yaml` (every part, its parent, the intents it serves and its stage). The shape is that of `docs/evals/bakeoff/drafts/specify-v4/SKILL.md`.

### 2. A business intent

Its page holds the outcome, why, asked by (a persona), a measurable proof it is met, must not, its stage, and the source lines it came from.

### 3. A feature holds its own ICE

Each feature is one page with Intent, Context and Expectation inside it. There is no separate `ice.md` for a product part, and no "Done means" line.

### 4. Trace or label

Every rule, number and limit cites the source line that says it, or carries an assumption tag.

### 5. A stated decision supersedes

When the person states a decision, each part it replaces shrinks to a stub of at most five lines naming what replaced it and why, and every page that still states the old rule is rewritten.

### 6. Only features that were asked

A feature is written only when a source asks for it or a stated need cannot work without it. Others go in the README under "not asked for, may be needed".

### 7. What goes

`_index.yaml` replaces the spine. The ontology file, the ICE node, the feature state of ADR 070 and the product profile are not part of the shape.

## Consequences

### Positive

- A product owner reads one README and trusts it; a builder starts from a feature page with no second question.
- A reversed decision leaves no page saying the old rule.
- Reading cost falls: one page per feature, product-wide rules said once.

### Negative / Risks

- Garura's existing model under `.garura/product/` is in the old shape and is not migrated by this ADR.
- Without the ontology file, the shape lives in the `specify-product` skill and its check script only. An ontology in a standard format can be written from this shape once real use has settled it.
- Known gap: because Garura's own model is in the old shape, the 11 commands do not read it. Garura's own work is tracked in issues and decision records until the model is written again.

## Alternatives Considered

- **No product model, tracker traceability only** (the lite edition as set on 2026-12-11) — the reference commands have no such model and lost TRUST in every judgment (findings §3).
- **Keep ICE as its own node** — it repeated the acceptance criteria and raised reading cost with no information gained (findings §2).
- **Keep the spine and ontology** — they belong to the product-management version ADR 072 removes.

## For the Person Who Accepts This

### The product profile and the ontology go without a stated replacement in the tests

- **What and where:** `core/components/context/standards/schemas/product-os/product-profile.yaml` and `ontology.md`, and Garura's own `.garura/product/product-os/`.
- **What is wrong, or worth knowing:** the bake-off's v4 skill had neither. The quality bar moves to `design-tech` (`tasks/plan.md`, step 3), but no test covered it.
- **Why it matters:** a project that relied on the profile's NFR levels loses them until `design-tech` sets a quality bar.
- **What this decision does:** drops both from the model's shape; Garura's own files stay as data (ADR 072 §4).
- **What you decide:** nothing, unless the profile should stay.

## Work This Creates

- Write `specify-product` and its check from the v4 skill (task 4 of `tasks/todo.md`).
- Rewrite `docs/philosophy/idsd.md` and the glossary entries for ICE, business intent and feature.

## References

- `docs/evals/bakeoff/findings-2026-12-12.md` §1, §2, §3
- `docs/evals/bakeoff/drafts/specify-v4/SKILL.md`, `scripts/check_model.py`

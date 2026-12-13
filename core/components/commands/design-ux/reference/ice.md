# design-ux: what it must do and never do

## Intent

**Goal.** Step 2 of doneness, "UX designed". From the product model under `product/`, write the
screens and flows a builder follows for every live feature, a short design-system page and the
accessibility floor for each flow, so a builder can build the interface without asking how a
screen behaves.

**Limits.**
- It reads `product/` and never changes it. When the model is silent or wrong, it writes a
  question in `design/ux/QUESTIONS.md`, never an edit.
- It designs only what the live features ask for. A screen no feature needs is not drawn.
- It names components and design tokens; it never writes code, picks a framework or builds a
  component.
- It follows what the repository already has (its tokens, its components, its type scale)
  before it proposes anything new.
- The floor is WCAG 2.2 AA: keyboard path, focus order, labels, contrast and motion.

**Fails if.**
- a live feature has no flow, or a flow names a feature that is not live;
- a flow breaks a product rule, or words a refusal itself instead of naming its Actions row;
- a state shows the person nothing, or an error state gives no message;
- a flow page lacks any part of the accessibility floor;
- the fresh-eyes reviewer is handed the author's reasoning, or more review rounds run than checks.fresh-review says;
- the person is asked more than once, or a stop that is on goes by without their yes.

## Context

- **Who runs it:** a product owner or a designer, after `specify-product` has confirmed the
  model, and before `design-tech`.
- **What it reads:** `product/README.md`, `product/_index.yaml`, `product/DATA.md`, every live
  capability's Actions table and every live feature page; the repository's own styles,
  tokens and components when it has any; the UX pages gathered for the run.
- **What it writes:** `design/ux/flows/<flow>.md`, `design/ux/DESIGN-SYSTEM.md`,
  `design/ux/QUESTIONS.md`, or only `design/ux/NO-SURFACE.md`; the run's status and run record.
- **Its stop:** `human.design-ux` in `.garura/core/config.yaml`.

## Expectation

- Scenario: S1 — every live feature in product/_index.yaml has a flow page that names it
- Scenario: S2 — every refusal of a live feature page is named in an error or empty state of a flow that names the feature, by its row of the Actions table; the row is there, and no flow copies its message
- Scenario: S3 — a product with no human-facing surface gets one page, design/ux/NO-SURFACE.md, and the command stops there
- Scenario: S4 — nothing under product/ changes during the run
- Scenario: S5 — every flow page states the accessibility floor: keyboard path, focus order, labels, contrast and motion
- Scenario: S6 — the person is asked once, and every open question in design/ux/QUESTIONS.md carries a proposed answer and what it rests on
- Scenario: S7 — every screen of a flow has its empty, loading, error and success states, and each error state names a refusal, gives its own message, or says which state of the design system it follows
- Scenario: S8 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in runs/approvals.md at each
- Scenario: S9 — the design-system page holds the layout grid, type scale, colour roles, spacing and components used, and says what in the repository it follows
- Scenario: S10 — at summary and full, a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S11 — a flow page is about 400 words and the design-system page about 450: the check warns over the limit and fails over 1.25 times it, and what every screen shares is written once
- Scenario: S12 — one script decides the settings, never prose: with screen-flows off (light) no flow is designed: one page, SCREENS.md, has a row for each screen of those features (who uses it, what it shows, what the person can do), and the command names it and stops; a risky feature gets its flow; the fresh-eyes review runs at deep, twice, and at light and standard only when checks.fresh-review asks for it; a value the person set wins
- Scenario: S13 — the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is, with every open question, the assumptions that matter most and links to the full files
- Scenario: S14 — the practice pages the run must have are copied into its own folder when it starts, the context-gatherer adds the ones this work needs, every skill and agent reads only those copies, and a must page that no tier of the context holds stops the run and is named

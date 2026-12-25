# design-ux: what it must do and never do

## Intent

**Goal.** Step 2 of doneness, "UX designed". From the product model under `<product>`, write the screens and flows a
builder follows for every live feature, a short design-system page and the accessibility floor for each flow, and show
them to the person as wires in text, as wireframes or as designed pages, so a person sees a screen before they say yes
and a builder builds it without asking.

**Limits.**
- The command holds the workflow: the steps, the stops and the checks. The UX designer does the work.
- It reads `<product>` and never changes it. When the model is silent or wrong, it writes a question in
  `<ux>/QUESTIONS.md`, never an edit.
- It designs only what the live features ask for. A screen no feature needs is not drawn.
- It names components and design tokens; it never writes the product's code, picks a framework or builds a component.
  The pages a person looks at are drawn by a script from what it wrote.
- It follows what the repository already has (its tokens, its components, its type scale) before it proposes anything new.
- The floor is WCAG 2.2 AA: keyboard path, focus order, labels, contrast and motion.

**Fails if.**
- a live feature has no flow, or a flow names a feature that is not live;
- a flow breaks a product rule, or words a refusal itself instead of naming its Actions row;
- a state shows the person nothing, or an error state gives no message;
- a flow lacks any part of the accessibility floor;
- a page a person opens needs a server or the network, runs a script, or is not what its source says;
- the fresh-eyes reviewer is handed the author's reasoning, or more review rounds run than checks.fresh-review says;
- the person is asked more than once, or a stop that is on goes by without their yes.

## Context

- **Who runs it:** a product owner or a designer, after `specify-product` has confirmed the model, and before `design-tech`.
- **What it reads:** nothing of the work itself. The UX designer reads `<product>`, the repository's own styles, tokens and
  components, and what the context holds for its role; the fresh-eyes reviewer reads `<product>` and the sources of the screens.
- **What it writes:** by the UX designer, `<ux>/screens/<flow>.md`, `<ux>/DESIGN-SYSTEM.md`, `<ux>/QUESTIONS.md`,
  `<ux>/SCREENS.md` for the features with no flow, or only `<ux>/NO-SURFACE.md`; by a script, the pages beside each source
  and `<ux>/index.html`; the run's status and run record. **Its stop:** `human.design-ux` in `.garura/core/config.yaml`.

## Expectation

- Scenario: S1 — every live feature in `<product>/_index.yaml` has a flow that names it, and in a flow of several features each screen says which it serves
- Scenario: S2 — every refusal of a live feature page is named in an error or empty state of a flow that names the feature, by its row of the Actions table; the row is there, and no flow copies its message
- Scenario: S3 — a product with no human-facing surface gets one page, `<ux>/NO-SURFACE.md`, and the command stops there
- Scenario: S4 — nothing under `<product>` changes during the run
- Scenario: S5 — every flow states the accessibility floor: keyboard path, focus order, labels, contrast and motion
- Scenario: S6 — the person is asked once, and every open question in `<ux>/QUESTIONS.md` carries a proposed answer and what it rests on
- Scenario: S7 — every screen of a flow has its empty, loading, error and success states, and each error state names a refusal, gives its own message, or says which state of the design system it follows
- Scenario: S8 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in `<evidence>/approvals.md` at each
- Scenario: S9 — the design-system page holds the layout grid, type scale, colour roles, spacing and components used, and says what in the repository it follows; with the code in repositories of its own, in which of them, read where the team keeps it and never changed
- Scenario: S10 — at summary and full, a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S11 — the source of a flow is about 400 words and the design-system page about 450: the check warns over the limit and fails over 1.25 times it, and what every screen shares is written once
- Scenario: S12 — one script decides the settings, never prose: screen-flows is wires at light, wireframes at standard and designed at deep; with wires or off no flow is designed, and one page, SCREENS.md, has a row for each screen of those features (who uses it, what it shows, what the person can do); with off nothing is drawn and the command names the page and ends, with any other value the person's stop applies; a risky feature gets its flow as wireframes; the fresh-eyes review runs once at standard, twice at deep and not at light, unless checks.fresh-review says otherwise; a value the person set wins
- Scenario: S13 — the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is, with every open question, the assumptions that matter most and links to the full files; it links the screens and says how to open them, and the script refuses a page that does not; each correction is kept with the issue, in `context/corrections/design-ux.md`, after those of earlier runs
- Scenario: S14 — the UX designer and the reviewer each ask the context for what their role must know, no part of the command names a page of the context, and at summary and full the run proves who asked and what came back from which tier and version
- Scenario: S15 — with wireframes or designed, `<ux>/index.html` lists every flow and screen by person with the features each serves, and each flow is one page in which a person steps through the screens by their own buttons and links and sees every state; a script draws them from the sources, fills in each refusal's message from the Actions table and escapes every word, and the check fails a page that is out of date, reaches out of its folder, runs a script, has a link to nowhere or an input with no label
- Scenario: S16 — with designed, the pages carry the colour roles, type scale and spacing of DESIGN-SYSTEM.md, dark only when it has dark values, and the check computes the contrast of each pair of roles and fails one below WCAG 2.2 AA
- Scenario: S17 — with wires, each screen of SCREENS.md is drawn in text, at most 60 characters wide and 20 lines, with its main action marked and a line that says what is there when it is empty and where each refusal shows; the drawing does not count as words
- Scenario: S18 — a design of before, with its flows as pages of words, still passes: such a page counts for its features until a run touches that flow and writes its source instead; the two never stand side by side
- Scenario: S19 — a script, never the command, says on which model and at which effort each agent starts: the UX designer on a model for each step of its job (models.ux-designer-ask, -design and -fix, opus unless the config names another), the reviewer on models.reviewer, and every agent at the effort its own file names
- Scenario: S20 — the check draws the screens and names every problem at once, and all of them go to one new UX designer, once in a run; when the check still fails after that round, or a file under `<product>` changed, the run stops and shows the person what fails
- Scenario: S21 — the screens are those of the product the work is on, in `.garura/product/ux/<name>/`, drawn from that product's model only: the product named, else the one kept for the issue, else the only one; with several and none named, the run stops and names them

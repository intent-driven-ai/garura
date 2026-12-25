# design-tech: intent, context, expectation

## Intent

Goal: turn the product model into the technical design a builder starts from without asking,
with the project's quality bar written down and every hard-to-undo choice recorded as an ADR.
This is step 3 of doneness: technical design, quality bar and ADRs.

Limits:
- The command holds the workflow: the steps, the stops and the checks. The tech lead does the work.
- It reads `<product>` and never changes it. A product rule that is wrong or silent becomes a
  question for the person, not an edit.
- It writes no application code and no task list (`shape-work` cuts the tasks).
- It follows the technology the repository and the person already chose; it never argues it.
- It asks the person only what the product, the repository and the context leave open: once before
  the design, when something must be settled first, and once at the end.

Fails if:
- an action of the product has no interface, or a refusal has no error code or has two;
- a technology choice has neither an official source nor the word UNVERIFIED;
- an enforced constraint has a number but no tool and command behind it;
- an ADR is written as accepted, or an answer from the model or the web is used, before a person said yes;
- a file under `<product>` is different after the run, or the project's own CLAUDE.md changed;
- DESIGN.md is over 350 lines, or the run writes more than four ADRs.

## Context

- Who runs it: a tech lead or a developer, after `specify-product` (and `design-ux` when the
  product has screens), before `shape-work`.
- What it reads: nothing of the work itself. The tech lead reads `<product>`, the sources under `<ux>`, the
  repository, and what the context holds for its role; the fresh-eyes reviewer reads `<product>` and the result.
- What it writes: `<arch>/DESIGN.md`; `<arch>/CONSTRAINTS.md`; one ADR per hard-to-undo choice in
  `<arch>/adr/`; the line that names the quality bar in `<notes>`; the run's status, run record and what it used.

## Expectation

- Scenario: S1 — every live Actions row has one interface, and every refusal maps to exactly one error code from the one error list
- Scenario: S2 — every stack choice names its version and cites an official documentation page, or says UNVERIFIED
- Scenario: S3 — the technology the repository already uses is followed and named, not argued or replaced in silence; with the code in repositories of its own, that of each of them, read where the team keeps it and never changed
- Scenario: S4 — the quality bar has Floor, Enforced, Measured and Exceptions, every enforced item names its tool and command, every exception an owner and an expiry
- Scenario: S5 — each hard-to-undo choice becomes a proposed ADR, accepted by a script and only after the person's yes to that choice; the last page says, from the run and never from the lead's words, which records were accepted when the person settled them and which wait for its yes
- Scenario: S6 — nothing under `<product>` is changed by the run
- Scenario: S7 — the command asks on one page before the design, only when something must be settled first, and on one page at the end, which follows human.design-tech; every question has a proposed answer that stands as the answer after a plain yes (a value, never a request for one), a question settled once is never asked again in the run, the quality bar at most four questions
- Scenario: S8 — every thing in DATA.md is mapped to storage, with the rules that protect correctness kept in the data layer
- Scenario: S9 — every interface says how a retried state change is recognised, or why a repeat is safe or unsafe
- Scenario: S10 — a fresh-eyes review checks the design against `<product>` without the author's reasoning, and every problem it finds is fixed or shown
- Scenario: S11 — a product owner can review the design in about 20 minutes: DESIGN.md is about 300 lines and never over 350, interfaces are one compact table for each capability, at most four ADRs of about 350 words are written, and every other choice is one line in the Decisions table
- Scenario: S12 — every outside check of the quality bar runs on the change since the base branch, never on the whole repository history; the check flags an Enforced row whose command scans the whole history
- Scenario: S13 — at summary and full, a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off. What the run writes down follows `evidence`: no run record at off, one of at most 150 words at summary, a status and a full record at full; the approval is kept in `<evidence>/approvals.md` at each
- Scenario: S14 — one script decides the settings, never prose: the fresh-eyes review runs once at standard, twice at deep and not at light, unless checks.fresh-review says otherwise; a value the person set wins. The collecting and the first page are there at every depth
- Scenario: S15 — each time, the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is, with every open question and links to the full files; each correction is kept with the issue, in `context/corrections/design-tech.md`, after those of earlier runs
- Scenario: S16 — the tech lead and the reviewer each ask the context for what their role must know, no part of the command names a page of the context, and at summary and full the run proves who asked, what came back from which tier and version, and that every new decision had its yes
- Scenario: S17 — `<arch>/DESIGN.md` says under "Watching it run" the two to four questions someone running the product will ask and the log, measure or alert that answers each, or "Nothing to watch:" with why when nothing runs
- Scenario: S18 — with human.design-tech off, what Phoenix context proposes is taken with no stop; an answer from the model or the web still stops the run for exactly that, says why, and is used only after the yes
- Scenario: S19 — the first page talks to an architect: one entry for each open area of architecture with what is to be decided, the recommendation and its engineering reason, the rejected alternatives, when to revisit it, and who recommends; what the person changes or says about the questions goes to the context, and a page whose questions are wrong is asked again
- Scenario: S21 — a script, never the command, says on which model and at which effort each agent starts: the tech lead on a model for each step of its job (models.tech-lead-ask, tech-lead-design and tech-lead-fix, opus unless the config names another; an older config that names only `writer` gets exactly these), and every agent at the effort its own file names
- Scenario: S22 — the check names every problem at once, and all of them go to one new tech lead, once in a run; when the check still fails after that round, the run stops and shows the person what fails
- Scenario: S20 — no file a person or a builder reads (the design, the quality bar, the records) names the internal id of a context part: each cites the subject and section, a product page and line, an official address, or UNVERIFIED
- Scenario: S23 — the design, the quality bar and the decision records are those of the product the work is on, in `.garura/product/arch/<name>/`, written from that product's model only: the product named, else the one kept for the issue, else the only one; with several and none named, the run stops and names them
- Scenario: S24 — `<arch>/DESIGN.md` says under Tests whether the project's test files can run apart (`Test files run apart: yes`), or why they cannot (`Test files run apart: no — <why>`); the check refuses a Tests section without that line

# design-architecture — ICE source

The clean ICE triple this play is compiled from. Update this and recompile via fix-play; never hand-edit the
compiled SKILL.md. Rebuilt with build-play for BI-2 (Spec → Design), capability "Design the technology and
architecture" (fn-set-architecture, fn-update-architecture); the earlier slice architecture lens ICE is replaced.
Approvals of this ICE were given in advance by the product owner on 2026-12-11 ("dont ask me anythign unless its a
p1").

## Intent

The architect runs /design-architecture to set the project's architecture, with its technology, once for the whole
project, or to update it when the project outgrows it. The play proposes the architecture's style, each main part
with its one job and its technology with the version, and each seam with what crosses it. Each choice comes from the
project's code first and then from Phoenix memory's architecture and technology learnings, with its reasons and its
source; a choice no source answers is researched only as a memory update a person approves, and until then it is a
named gap. The architect confirms each choice, and only confirmed choices come into force. An update is written as a
new version that replaces the one before and keeps it readable, with what changed and why. Every slice is then
designed and built on the architecture in force, and nothing waits for a choice that is missing.

### Constraints

- C1 — The architecture covers the whole project, never one slice: its style, each main part named by its one job
  with its technology as a real product and version, and each seam between two parts with what crosses it.
- C2 — Each choice the project's code does not settle comes from Phoenix memory's architecture and technology
  learnings first, read through the memory tool, with the conditions each learning fits. Only when no learning
  answers is the choice researched, and the research is used only after a person approves it as a memory update.
  Nothing comes from what the agent knows by itself.
- C3 — Each choice carries its reasons, its source (the project's file and lines, the memory path and lines, or the
  approved memory update) and the person who confirmed it. A choice no source answers is written as a gap, with the
  memory update raised for it, and holds no answer.
- C4 — Only the architect confirms a choice. Each proposed choice is shown with its reasons and source, and the
  architect's answer is recorded per choice; a choice that is not confirmed does not come into force.
- C5 — A choice never contradicts what the project's code already uses, unless the update says so and why.
- C6 — The architecture is never edited in place. Each run that changes it writes a new version, which names the
  version it replaces, and every earlier version stays as it was. Exactly one version is in force.
- C7 — After an update, exactly one answer is in force for each job, and each changed or removed choice says what
  replaced it and why.
- C8 — Nothing waits for the architecture: a missing choice is a gap that later work reads, and no other play is
  stopped by it.
- C9 — The run writes only the architecture's folder and its own records; it changes no product-model page, plan,
  issue or other standard.
- C10 — The run opens its work with start-work and lands it through commit-work, review-work, validate-work and
  merge-work, each as its own step; the merge keeps its pinned stop.
- C11 — Plain words and personas; no real person's name.

### Failure conditions

- F1 — The architecture describes one slice, or a main part has no job or two parts hold the same job, or a part's
  technology names no real product or version, or a seam does not say what crosses it.
- F2 — A choice was made with no source in the project's code, in memory or in an approved memory update.
- F3 — A choice is in force with no person's confirmation, or a gap holds an answer.
- F4 — A choice contradicts what the project's code already uses and no update explains it.
- F5 — An earlier version was edited or lost, or two versions are in force.
- F6 — After an update, two answers are in force for one job, or a changed choice does not say what replaced it and
  why.
- F7 — Work stopped because a choice was missing.
- F8 — The run changed a file outside the architecture's folder and its own records.
- F9 — The end sequence was skipped or run as one step, or the change merged without the pinned stop.

## Expectation

### Success scenarios

- S1 — (architect, a first architecture) Given a project with a web page and an API and no architecture yet, when the
  architect runs /design-architecture and confirms the choices, then version 1 is in force, with a modular style,
  three parts each with one job and a technology with its version, two seams each with what crosses them, and each
  choice with its source in memory or the project's code. Measure: the architecture check reads ok, and every choice
  reads confirmed with a source.
- S2 — (architect, a choice memory cannot answer) Given a project that needs a message queue and no memory learning
  covers one, when the run proposes the architecture, then the queue is written as a gap with a memory update raised,
  and the rest comes into force. Measure: the gap holds no answer and names its memory update, and the check reads ok.
- S3 — (architect, an update) Given version 1 in force and a project that now needs a search store, when the architect
  runs /design-architecture and confirms the change, then version 2 is in force, names version 1, and adds the store
  with its reason; version 1 is unchanged. Measure: the version check reads ok — version 1's fingerprint is unchanged
  and only version 2 is in force.
- S4 — (architect, a choice not confirmed) Given a proposed choice the architect sends back, when the run writes,
  then that choice is not in force and is listed as proposed. Measure: the architecture holds no unconfirmed choice
  in force.
- S5 — (developer, the code already decides) Given a project whose code already uses one database, when the run
  proposes, then the architecture names that database with the code as its source. Measure: the choice's source is
  the project's file and lines.

### Done means

- D1 — the architecture check reads ok: whole-project parts with one job each, technology with versions, seams with
  what crosses them, every choice with a source and every gap with its memory update.
  check: { type: field_equals, file: "context/design-architecture/architecture-check.json", field: "ok", equals: true }
- D2 — the confirmation record reads ok: every choice in force was confirmed by the architect.
  check: { type: field_equals, file: "context/design-architecture/confirmation.json", field: "ok", equals: true }
- D3 — the version check reads ok: one version in force, earlier versions unchanged, one answer per job.
  check: { type: field_equals, file: "context/design-architecture/version-check.json", field: "ok", equals: true }
- D4 — the scope check reads ok: only the architecture's folder and the run's records changed.
  check: { type: field_equals, file: "context/design-architecture/scope-check.json", field: "ok", equals: true }

### Recovery (one per failure condition)

- REC1 (F1) — draw the architecture again for the whole project, one job per part, a real product and version for
  each, and what crosses each seam. Handoff: autonomous.
- REC2 (F2) — take the choice out and write it as a gap with a memory update raised. Handoff: autonomous.
- REC3 (F3) — take the unconfirmed choice out of force and show it to the architect; empty the gap's answer. Handoff:
  human.
- REC4 (F4) — follow the project's code, or write the update that says why it changes. Handoff: autonomous.
- REC5 (F5) — restore the earlier version from git, write the change as a new version, and keep one in force.
  Handoff: autonomous.
- REC6 (F6) — keep one answer per job and say what replaced each changed choice and why. Handoff: autonomous.
- REC7 (F7) — write the missing choice as a gap and let the work go on. Handoff: autonomous.
- REC8 (F8) — undo each change outside the architecture's folder and the run's records. Handoff: autonomous.
- REC9 (F9) — run each end play as its own step and hold the merge for its pinned stop. Handoff: human.

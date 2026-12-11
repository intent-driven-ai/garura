# design-surface — ICE source

The clean ICE triple this play is compiled from. Update this and recompile via fix-play; never hand-edit the
compiled SKILL.md. Rebuilt with build-play for BI-2 (Spec → Design), capability "Manage surfaces"
(fn-declare-surfaces, fn-update-surfaces); the earlier slice UX lens ICE is replaced. Approvals of this ICE were given
in advance by the product owner on 2026-12-11 ("dont ask me anythign unless its a p1").

## Intent

The product owner runs /design-surface to declare each surface the project has, once for the whole project, or to
update the surfaces when the project gains or drops one or a surface must change. For each surface the play proposes
its kind, who opens it and what they do there, its properties (what it offers and how it behaves) and the guidelines
every design on it must handle, each with its reason and its source in the project's own memory and code first, then
Garura memory, then Phoenix memory; anything no source answers is researched only as a memory update a person
approves, and until then it is a named gap. The product owner confirms each part, and only confirmed parts come into
force. An update is written as a new version that replaces the one before and keeps it readable. Every design on a
declared surface then follows its properties and guidelines, and nothing waits for a surface that is not declared.

### Constraints

- C1 — The surfaces cover the whole project, never one slice. Each declared surface has one kind from the surface
  rule's list (browser dashboard, API, command line, library, internal service), who opens it and what they do there,
  its properties and its guidelines. A kind the list does not hold is written as a gap.
- C2 — Each surface, property and guideline comes from the project's own memory and code first, then Garura memory,
  then Phoenix memory, through the memory tool. Only when none answers is it researched, and the research is used
  only after a person approves it as a memory update. Nothing comes from what the agent knows by itself.
- C3 — Each part carries its reason, its source and the person who confirmed it. A part no source answers is written
  as a gap with the memory update raised for it, and holds no answer.
- C4 — Each guideline serves a property of its surface or a quality level of the product profile, names which, and
  never changes the profile.
- C5 — Only the product owner confirms a surface, a property, a guideline or an update; the answer is recorded per
  part, and a part that is not confirmed does not come into force.
- C6 — The surfaces are never edited in place. Each run that changes them writes a new version, which names the
  version it replaces, and every earlier version stays as it was. Exactly one version is in force.
- C7 — After an update, exactly one answer is in force for each property or guideline of a surface, and each changed
  or removed part says what replaced it and why.
- C8 — Nothing waits for the surfaces: a missing surface, property or guideline is a gap that later work reads, and
  no other play is stopped by it.
- C9 — The run writes only the surfaces' folder and its own records; it changes no product-model page, profile, plan,
  issue or other standard.
- C10 — The run opens its work with start-work and lands it through commit-work, review-work, validate-work and
  merge-work, each as its own step; the merge keeps its pinned stop.
- C11 — Plain words and personas; no real person's name.

### Failure conditions

- F1 — A surface describes one slice, or has no kind from the list (and no gap), no one who opens it, or no
  properties or guidelines and no gap.
- F2 — A surface, property or guideline was declared with no source in memory, the project or an approved memory
  update.
- F3 — A part is in force with no person's confirmation, or a gap holds an answer.
- F4 — A guideline serves no property and no quality level of the profile, or it changes the profile.
- F5 — An earlier version was edited or lost, or two versions are in force.
- F6 — After an update, two answers are in force for one property or guideline, or a changed part does not say what
  replaced it and why.
- F7 — Work stopped because a surface, a property or a guideline was not declared.
- F8 — The run changed a file outside the surfaces' folder and its own records.
- F9 — The end sequence was skipped or run as one step, or the change merged without the pinned stop.

## Expectation

### Success scenarios

- S1 — (product owner, the first surfaces) Given a project with a browser page and a command line and no surfaces
  declared, when the product owner runs /design-surface and confirms, then version 1 is in force with two surfaces,
  each with its kind, who opens it, its properties and its guidelines, each part with its source. Measure: the
  surfaces check reads ok, and every part reads confirmed with a source.
- S2 — (product owner, a kind the list lacks) Given a project that ships a mobile app, when the run proposes, then the
  mobile surface is written as a gap with a memory update raised, and the other surfaces come into force. Measure:
  the gap holds no answer and names its memory update.
- S3 — (product owner, an update) Given version 1 in force and a browser page that must now work on a phone screen,
  when the product owner confirms the change, then version 2 is in force with the new property and its reason, and
  version 1 is unchanged. Measure: the version check reads ok.
- S4 — (product owner, a guideline with no property) Given a proposed guideline that serves no property and no
  quality level, when the check runs, then the guideline is sent back and not written. Measure: no guideline in
  force lacks the property or quality level it serves.
- S5 — (developer, the code already shows the surface) Given a project whose code installs a command, when the run
  proposes, then the command line surface names that command with the code as its source. Measure: the surface's
  source is the project's file and lines.

### Done means

- D1 — the surfaces check reads ok: whole-project surfaces, each with a kind from the list (or a gap), who opens it,
  properties and guidelines; every part with a source, every gap with its memory update, every guideline serving a
  property or quality level.
  check: { type: field_equals, file: "context/design-surface/surfaces-check.json", field: "ok", equals: true }
- D2 — the confirmation record reads ok: every part in force was confirmed by the product owner.
  check: { type: field_equals, file: "context/design-surface/confirmation.json", field: "ok", equals: true }
- D3 — the version check reads ok: one version in force, earlier versions unchanged, one answer per property and
  guideline.
  check: { type: field_equals, file: "context/design-surface/version-check.json", field: "ok", equals: true }
- D4 — the scope check reads ok: only the surfaces' folder and the run's records changed.
  check: { type: field_equals, file: "context/design-surface/scope-check.json", field: "ok", equals: true }

### Recovery (one per failure condition)

- REC1 (F1) — declare the surface again for the whole project, with a kind from the list or a gap, who opens it, its
  properties and guidelines. Handoff: autonomous.
- REC2 (F2) — take the part out and write it as a gap with a memory update raised. Handoff: autonomous.
- REC3 (F3) — take the unconfirmed part out of force and show it to the product owner; empty the gap's answer.
  Handoff: human.
- REC4 (F4) — tie the guideline to the property or quality level it serves, or drop it; undo any change to the
  profile. Handoff: autonomous.
- REC5 (F5) — restore the earlier version from git, write the change as a new version, and keep one in force.
  Handoff: autonomous.
- REC6 (F6) — keep one answer per property and guideline and say what replaced each changed part and why. Handoff:
  autonomous.
- REC7 (F7) — write the missing part as a gap and let the work go on. Handoff: autonomous.
- REC8 (F8) — undo each change outside the surfaces' folder and the run's records. Handoff: autonomous.
- REC9 (F9) — run each end play as its own step and hold the merge for its pinned stop. Handoff: human.

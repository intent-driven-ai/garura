# Assumptions

- A1 — The person is known by a name set once where Argus runs, with no sign-in. Basis: issue-1085.md:31 needs who; statement-2026-12-15.md:1 puts hosting for many users later.
- A3 — A command reads a swiped answer once its undo time ends; a typed answer or rejection has no undo, and is read at once. Basis: issue-1087.md:12 offers undo for swipes only.
- A5 — Every refusal message the sources do not quote is proposed wording, for the product owner to approve. Basis: no source gives Argus's own messages.
- A6 — A reply typed at the terminal answers the whole stop: Argus answers to its cards stop counting, and later ones are refused. Basis: issue-1085.md:32 keeps both ways; issue-1086.md:12 waits for every card.
- A7 — Refusing a lesson and leaving a task out are typed choices that need no reason. Basis: issue-1087.md:10 makes every change typed; issue-1096.md:21 and issue-1091.md:22 ask for no reason.
- A8 — One stop of one page is answered in under five minutes. Basis: "a few minutes" (issue-1085.md:5) for a page of at most 600 words (issue-1085.md:9).
- A9 — A typed change starts from a choice its card lists (answer, edit, send back, drop), picked, never read from free words. Basis: issue-1085.md:30, issue-1097.md:23.
- A10 — Swiping right on the verdict card or the smaller suggestions card of Review 6 means "seen", and asks for nothing more. Basis: issue-1093.md:13, 16, 18.
- A11 — "Not a problem" is kept like an acceptance, with the name and the reason, and the next review does not raise it again. Basis: issue-1093.md:9, 23, 33.
- A12 — A card left for later comes back once, at the end; left again, it waits listed under "All caught up" for the next opening. Basis: issue-1087.md:9, 13.
- A14 — Garura's work never waits for Argus; a job goes on when Argus cannot be reached. Basis: issue-1085.md:32 makes Argus never the only way.
- A15 — Each developer is known by their Argus agent's ID and the name set in their Garura, sent with each job. Basis: statement-2026-12-15-d.md:2 gives each developer an agent with its ID.
- A16 — Rejecting needs comments; a rejection with no words is refused. Basis: "rejected with comments" (statement-2026-12-15-b.md:1).
- A17 — Assigning an issue in Argus changes nothing in the tracker; Argus only reads its issues. Basis: issue-1085.md:30, Argus never changes anything itself; statement-2026-12-15-c.md:1 only says the orchestrator looks at them.
- A18 — The connected tracker is the one named where Argus runs, the tracker the developers' Garura works from. Basis: "the connected trcker" (statement-2026-12-15-c.md:1).
- A19 — One issue is assigned to one developer at a time. Basis: statement-2026-12-15-c.md:1 says "assign work to agents" and names no sharing.
- A20 — A developer's queue is picked up in the order the work was assigned, first assigned first. Basis: "pick the next work in queue" (statement-2026-12-15-d.md:1).

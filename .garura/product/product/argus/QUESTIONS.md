# Open questions

## Settled
- Q1 — How does a phone reach Argus: Argus runs as a server, installed locally or at an address in Garura's settings; talk goes one way. Decided 2026-12-15 (statement-2026-12-15.md:1, 8, 10)
- Q2 — What a swipe right means on a bug: it is approved as a bug and needs fixing. On a product model change with an open bug, it accepts the change, bug and all. Decided 2026-12-15 (statement-2026-12-15-b.md:1, statement-2026-12-15.md:2)
- Q3 — Is dragging the work list allowed: yes. Decided 2026-12-15 (statement-2026-12-15.md:5)
- Q4 — What a swipe left means: always "leave it for later"; saying no is a separate rejection with comments. Decided 2026-12-15 (statement-2026-12-15-b.md:1)
- Q5 — Which states of an agent's job show: the states Garura tracks, as Garura names them. Decided 2026-12-15 (statement-2026-12-15-b.md:1)
- Q6 — Does the orchestrator assign work in Argus: yes, from the issues of the connected tracker, to developers' agents, each of which takes it through its own Argus agent. Decided 2026-12-15 (statement-2026-12-15-c.md:1)
- Q7 — Does assigned work start on its own: no; it waits in the developer's queue until they ask an agent to pick it up. Decided 2026-12-15 (statement-2026-12-15-d.md:1)
- Q8 — Who gives a developer their Argus agent: each developer has one with its ID, set up apart from Garura; it claims its rights from Argus in the background. Decided 2026-12-15 (statement-2026-12-15-d.md:2, statement-2026-12-15-g.md:3)
- Q9 — Must anyone approve a new Argus agent: Argus accepts an agent it knows; one it does not know waits, with a handshake, until approved. Decided 2026-12-15 (statement-2026-12-15-e.md:1)
- Q10 — What an approved Argus agent may do: each task needs a claim; now read the event queue, send the status of its current jobs, use the Argus tool. Decided 2026-12-15 (statement-2026-12-15-f.md:3)
- Q11 — Who approves a waiting Argus agent: an admin; for now Argus approves it automatically. Decided 2026-12-15 (statement-2026-12-15-f.md:4)
- Q12 — When Argus knows an agent: when an admin pre-approved it and it registers with the ID it was given. Decided 2026-12-15 (statement-2026-12-15-f.md:5-11)
- Q13 — Where the admin gets the prompt that installs Garura: from Argus, when she pre-approves the developer's agent. Decided 2026-12-15 (statement-2026-12-15-g.md:15)
- Q14 — How the Argus agent sends and reads: it has a queue of its own; it sends events while it goes on reading. Decided 2026-12-15 (statement-2026-12-15-g.md:16)
- Q15 — Does the Argus agent sit inside Garura: no, beside it, from one script with Garura; running it without Garura is for the technical design. Decided 2026-12-15 (statement-2026-12-15-h.md:3)

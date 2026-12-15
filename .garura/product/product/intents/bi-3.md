# See how every developer's agents work

**Outcome:** An orchestrator who assigns work to developers, each with agents at their disposal, opens Argus like a control centre and sees, for each developer, how many agents are working, which issues they work on, which models they use and how many tokens they use, and the jobs planned next (statement-2026-12-15-b.md:1, statement-2026-12-15.md:7).
**Why:** The person called this very important: Argus is to show all the agents that are running and which jobs they are performing (statement-2026-12-15.md:7), so the orchestrator can see how the agents go about the work she assigned (statement-2026-12-15-b.md:1).
**Asked by:** the orchestrator
**Proof it is met:**
- Every agent job each developer's Garura reports shows in Argus under that developer, with its issue, model, tokens and state, in the states Garura tracks (statement-2026-12-15-b.md:1, statement-2026-12-15.md:7-8).
- No job waits on Argus: Garura's work goes on when Argus cannot be reached (A14).
**Must not:** Argus never sends anything to the machine Garura runs on; Garura sends, and Argus shows (statement-2026-12-15.md:8). Argus never shows a job state Garura does not track (statement-2026-12-15-b.md:1).
**Stage:** confirmed - 2026-12-15
**Source:** statement-2026-12-15.md:7-10, statement-2026-12-15-b.md:1

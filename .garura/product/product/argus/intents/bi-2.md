# Every answer reaches the command that asked

**Outcome:** When a Garura command stops, it sends the stop to Argus, which shows it without knowing anything about the command; the command asks Argus for the person's answers and reads them without knowing they came from Argus, then carries on (issue-1086.md:5, issue-1085.md:37, statement-2026-12-15.md:8).
**Why:** An answer given on a phone or a laptop is worth nothing unless the command that asked for it reads it as a typed reply and goes on (issue-1085.md:37, issue-1086.md:11).
**Asked by:** the product owner
**Proof it is met:**
- Every answer given in Argus reaches the command that asked for it, and the command carries on (issue-1085.md:37).
- Every command that stops sends its cards, and its check fails if a card and the page say different things (issue-1086.md:17).
- An answer from Argus passes the run check the way a typed answer does, with who and when (issue-1086.md:18).
- A changed page never accepts an answer to its older version (issue-1086.md:19).
**Must not:** A card with no answer never lets the command go on, and leaving a card for later is never read as a "no" (issue-1086.md:12).
**Stage:** confirmed - 2026-12-15
**Source:** issue-1085.md:26-37, issue-1086.md:1-19, statement-2026-12-15.md:8-10

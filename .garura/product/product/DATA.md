# What the product keeps

## Stop
- Facts: the project; the step, that is the command that stopped and its review; when it stopped; the page it wrote (issue-1086.md:9, issue-1087.md:14).
- States: waiting -> carried on, when every current card that needs an answer has one the command has read (issue-1086.md:12); waiting -> answered at the terminal, when the person typed the reply there first (issue-1085.md:32, A6).
- Who: a Garura command writes it; the product owner sees it in Argus.

## Card
- Facts: its stop; its card type, for now a product model card or a decision record card (statement-2026-12-15-b.md:1); its kind inside that type (a goal, a feature, a replaced rule, an assumption, an open question, a hard-to-undo choice) (issue-1088.md:13-17, issue-1090.md:13); its content; the choices it offers for a typed change (A9); on a question card, the proposed answer, what it rests on, why it matters and the examples (issue-1086.md:9); its fingerprint (issue-1086.md:10).
- States: unread -> answered, by a swipe right, a typed change or a rejection; unread -> left for later -> unread again at the end of the stack, once (issue-1087.md:9, A12); left for later -> unread in its place, by undo within 30 seconds (statement-2026-12-15-b.md:1); answered -> unread, when its fingerprint changes (issue-1086.md:10) or its swipe is undone.
- Who: a Garura command writes it; the product owner sees it; Argus never changes it (issue-1085.md:30).

## Answer
- Facts: its card; the fingerprint of the card the person saw; who gave it (A1) and when (issue-1085.md:31); its kind: an approval (a swipe right), a typed change, or a rejection (statement-2026-12-15-b.md:1); for a typed change, the choice picked from the card (A9) and the typed text; for a rejection, the comments (A16); the reason, when it sends back or drops a feature (issue-1087.md:10, issue-1088.md:24).
- States: given -> withdrawn, by undo within 30 seconds of a swipe (statement-2026-12-15-b.md:1); given -> read by the command, at once when typed or rejected and once the undo time has passed when swiped (A3); given -> no longer counts, when its card's fingerprint changes (issue-1086.md:10) or the stop was answered at the terminal (A6).
- Who: Argus writes it, and nothing else (issue-1086.md:11), and keeps it until the command that asked asks for it (statement-2026-12-15.md:8).

## Agent job
- Facts: the developer whose agent does it (A15); the project; the issue it works on; the command; the agent; what the job is; the model the agent uses; the tokens it has used so far; its state; when the state last changed (statement-2026-12-15-b.md:1, statement-2026-12-15.md:7).
- States: the states Garura tracks for a job, named as Garura names them, for example planned and running (statement-2026-12-15-b.md:1, statement-2026-12-15.md:7). Argus adds none.
- Who: each developer's Argus agent sends it to Argus, not Garura (statement-2026-12-15.md:8, statement-2026-12-15-g.md:13); Argus keeps it and never changes it (issue-1085.md:30); the orchestrator sees it (statement-2026-12-15-b.md:1).

## Argus agent
- Facts: its ID, given when an admin pre-approves it (statement-2026-12-15-f.md:5, 11), or else when the agent is set up (statement-2026-12-15-d.md:2, statement-2026-12-15-g.md:3); the developer it belongs to, by their name (A15); its claims, one for each task it can do, now: read the event queue, send the status of its current jobs, use the Argus tool, which it gets from Argus when it registers (statement-2026-12-15-f.md:3, statement-2026-12-15-e.md:1); for a pre-approved agent, who pre-approved it and when (statement-2026-12-15-f.md:5); for an agent Argus did not know, its handshake, its registration events, and that it was approved automatically, and when (statement-2026-12-15-e.md:1, statement-2026-12-15-f.md:4); on the developer's machine, the events it got from Argus, the queue of taken Assignments among them, in a queue of its own that it reads while it sends (statement-2026-12-15-d.md:1-2, statement-2026-12-15-g.md:16).
- States: pre-approved -> claimed, when it registers with the ID it was given (statement-2026-12-15-f.md:11); installed -> waiting for approval, when it registers and Argus does not know it; waiting for approval -> claimed, when it is approved, automatically for now, and the agent reads its claims (statement-2026-12-15-e.md:1, statement-2026-12-15-f.md:4).
- Who: every developer who runs Garura has one, set up apart from Garura and installed beside it (statement-2026-12-15-h.md:3), and it works in the background (statement-2026-12-15-d.md:2, statement-2026-12-15-g.md:3); an admin pre-approves or approves it, and for now Argus approves a waiting agent by itself (statement-2026-12-15-f.md:4-5). Only its own agent ever uses its claims; its developer may ask it for the events it keeps (statement-2026-12-15-d.md:2).

## Assignment
- Facts: the issue of the connected tracker, by its number and title (statement-2026-12-15-c.md:1, A18); the developer it goes to; who assigned it (A1) and when; when it was taken.
- States: assigned -> taken, when the developer's Argus agent asks for it (statement-2026-12-15-c.md:1, statement-2026-12-15.md:8). Once taken, it waits in the developer's queue until they ask an agent to pick it up (statement-2026-12-15-d.md:1).
- Who: the orchestrator makes it; the developer's Argus agent takes it; Argus writes it and never changes the tracker (A17).

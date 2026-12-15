# Capability: hand a stop over as cards, and read the answers back

**For:** Argus shows a stop without knowing the command, and the command reads the answers without knowing they came from Argus (issue-1086.md:5).
**Serves:** bi-2

## In / Out / Never
- In: the cards a command sends to Argus for its stop page, their fingerprints, the answers Argus keeps for the command, and when an answer counts.
- Out: how the person answers (dom-answering).
- Never: a command goes on past a card with no answer (issue-1086.md:12). Never an answer to an older version of a card counts (issue-1086.md:19).

## Rules
1. Beside its page, the command sends the same content to Argus as cards: one for each thing approved, each change, each assumption that matters, and each open question with its proposed answer, what it rests on, why it matters and the examples (issue-1086.md:9, statement-2026-12-15.md:8).
2. Each card carries a fingerprint of its content. When the page changes, a card with a new fingerprint is unread again, and an old answer no longer counts (issue-1086.md:10). A card whose fingerprint did not change keeps its answer, so only what changed comes back (issue-1088.md:25).
3. Argus keeps the answers until the command asks for them; it never sends anything to the machine Garura runs on. The command reads them like a typed reply (issue-1086.md:11, statement-2026-12-15.md:8).
4. A card that has no answer keeps the command waiting. Leaving a card for later is not a "no" (issue-1086.md:12).
5. Argus runs as a server: on the person's machine, or at an address Garura's settings name (statement-2026-12-15.md:8, 10).
6. The terminal keeps working; Argus is another way to answer, never the only one (issue-1085.md:32). A reply typed at the terminal answers the whole stop: answers given in Argus to its cards stop counting, and later ones are refused (A6).
7. A swiped answer is read once its undo time has passed, a typed one at once (A3). Each answer names who gave it (A1), when, and the fingerprint of the card they saw (issue-1085.md:31, issue-1086.md:18).

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Send the cards of a stop | a Garura command | its stop page | the cards, each with its fingerprint, kept by Argus | a card and the page say different things: no message, because the command's own check fails the run |
| Ask for the answers | a Garura command | its stop | the answers to its current cards, as a typed reply, each with who and when | Argus cannot be reached: no message, because the command keeps waiting and the terminal still answers; a card has no answer: no message, because the command keeps waiting; an answer was given to an older fingerprint: no message, because that answer no longer counts and the card is unread again |

## Sources
- statement-2026-12-15.md:8-10
- issue-1086.md:1-19
- issue-1085.md:26-37
- issue-1088.md:25

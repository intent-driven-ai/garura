# #1086 Garura hands each review to Argus as cards and reads the answers back

## What is wanted

When a Garura command stops for a person, Argus can show that stop without knowing anything about the command, and the command can read the person's answers without knowing they came from Argus.

## How it works

- Beside the one page it already writes (`stop.md`), the command writes the same content as cards: one card for each thing being approved, one for each thing that changed, one for each assumption that matters, and one for each open question with its proposed answer, what it rests on, why it matters and the examples.
- Each card carries a fingerprint of its content. When the page changes, a card with a new fingerprint is unread again, and an old answer no longer counts.
- Argus writes the answers to a file beside it. The command reads them like a typed reply.
- A card that has no answer keeps the command waiting. Leaving a card for later is not a "no".
- It works on one machine with no server and no network.

## Done when

- [ ] Every command that stops writes its cards, and its check fails if a card and the page say different things.
- [ ] An answer from the file passes the run check the way a typed answer does, with who and when.
- [ ] A changed page never accepts an answer to its older version.



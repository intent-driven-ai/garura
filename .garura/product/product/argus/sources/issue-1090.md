# #1090 Review 3: what is it built with, and what must every change pass?

## When it happens

After `/design-tech`, before the work is cut into tasks.

## What the person decides

The few choices that are hard to undo later, and the quality bar every change is held to. The person does not have to be a developer to answer.

## The cards

- One card for each hard-to-undo choice: what is chosen, why, what else was considered and why it lost, and what undoing it later would cost. Approving the card accepts that decision record.
- One card for what it costs to run, saying plainly which prices are not confirmed.
- One card for each line of the quality bar: the check, its number and why that number.
- The assumptions and open questions, such as where the data is kept.

**Every card works the same way:** swipe right to approve it, swipe left to leave it for later (it stays unread, and Garura keeps waiting), or type a change: an answer, an edit, or "send it back" with the reason.

## What the answers do

- An approved choice becomes an accepted decision, with who accepted it and when. A choice sent back is worked out again with the reason in hand.
- The approved quality bar is what every later review and build is checked against. Nothing can lower it without a new card here.

## Examples

- A clinic accepts a database that cannot hold two visits at the same time.
- A bank refuses a service whose data leaves the country, with that reason.

## Done when

- [ ] Every decision that is hard to undo can be accepted or refused on its own card.
- [ ] The quality bar is approved line by line, in words a person who does not write code understands.



# Capability: catch up on what waits, one card at a time

**For:** catching up like on messages, one card at a time (issue-1087.md:5).
**Serves:** bi-1

## In / Out / Never
- Out: what each review shows (cap-reviews); how answers reach a command (cap-cards-and-answers).
- Never: a card that needs a file (issue-1085.md:5, 36).

## Rules
1. Swipe right accepts what the card proposes, and the card says what (statement-2026-12-15.md:2). Swipe left always leaves it for later (statement-2026-12-15-b.md:1), back at the end (issue-1087.md:9), once (A12).
2. Every change is typed from a choice the card lists: an answer, an edit, or "send it back" with a reason (issue-1087.md:10, A9). Saying no is a rejection with comments (statement-2026-12-15-b.md:1).
3. On a question card, swiping right accepts the proposed answer (issue-1087.md:11).
4. After each swipe, an undo button counts down 30 seconds beside the next card; one click undoes (statement-2026-12-15-b.md:1, issue-1087.md:12). Typed answers have no undo (A3).
5. One stack for all projects, newest stop first, each card naming its project and step (issue-1087.md:14).
6. Everything works by keyboard and screen reader (issue-1087.md:15).
7. Nothing is lost when the page closes half-way (issue-1087.md:20). Messages are proposed (A5).

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| See what waits | product owner | nothing | the waiting cards, and how many | nothing waits: "All caught up", listing cards left for later |
| Approve a card | product owner | the card | an approval, or the proposed answer | the card changed since it was shown: "This card has changed. Read it again before you answer."; the stop was already answered at the terminal: "This was already answered at the terminal." |
| Leave a card for later | product owner | the card | the card, at the end | the stop was already answered at the terminal: as in Approve a card |
| Type a change | product owner | the card, a choice, the text | a typed change | no choice is picked: "Pick what you want to do with this card."; the text is empty: "Type your answer, or swipe right to approve."; it sends back or drops with no reason: "Say why."; the card changed since it was shown: as in Approve a card; the stop was already answered at the terminal: as in Approve a card |
| Reject a card | product owner | the card, the comments | a rejection | there are no comments: "Say why you reject it."; the card changed since it was shown: as in Approve a card; the stop was already answered at the terminal: as in Approve a card |
| Undo the last swipe | product owner | nothing | the card back, unread | the undo time has passed: no message, because undo is gone |

## Sources
- statement-2026-12-15.md:2
- statement-2026-12-15-b.md:1
- issue-1087.md:1-21
- issue-1085.md:5, 30-32, 36

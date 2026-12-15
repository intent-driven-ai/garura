# Capability: answer the reviews, one card type at a time

**For:** the person answers each command's review from a phone or a laptop, without a file (issue-1085.md:13-24, 36, statement-2026-12-15-i.md:3). Argus is built by card types: for now the product model cards of Review 1 and the decision record cards of Review 3; the other reviews are dropped for later (statement-2026-12-15-b.md:1).
**Serves:** bi-1

## In / Out / Never
- In: product model cards (Review 1) and decision record cards (Review 3) (statement-2026-12-15-b.md:1).
- Out: how a card is answered (cap-catch-up); what the command does with an answer (issue-1085.md:30); every other card type, including the cost and quality bar cards of Review 3, until it is asked for (statement-2026-12-15-b.md:1).
- Never: Argus decides, writes or changes anything but the person's answer (issue-1085.md:30, issue-1086.md:11).

## Rules
1. Every card: swipe right, swipe left for later, reject with comments, or type a change (issue-1088.md:19; statement-2026-12-15-b.md:1; cap-catch-up).
2. A swipe right accepts what the card shows (statement-2026-12-15.md:2): a product model change goes into the model, an open bug and all; a decision record is approved. On a card that shows a bug, a swipe right approves it as a bug, which then needs fixing (statement-2026-12-15-b.md:1).
3. Each review shows its assumptions and open questions as cards, with proposed answers (issue-1089.md:17, issue-1088.md:16-17).
4. Every card says it in plain words, never as a file, a test name or code (issue-1085.md:36).
5. Messages are proposed (A5).

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Approve a decision record | product owner | a decision record card, by a swipe right | the record approved, with who and when | the card changed since it was shown: as in Approve a card |

## Sources
- statement-2026-12-15.md:2
- statement-2026-12-15-b.md:1
- issue-1085.md:13-24, 30, 36
- issue-1088.md, issue-1089.md:17, issue-1090.md

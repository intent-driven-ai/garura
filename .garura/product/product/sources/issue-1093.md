# #1093 Review 6: what do we do about what the reviewers found?

## When it happens

After `/review-work` has read a change. The reviewers decide the verdict by rule; this review is for what happens next.

## What the person decides

For each problem found: fix it now, accept it with a reason, or explain why it is not a problem.

## The cards

- One card for the verdict and what the change delivers.
- One card for each problem that must be fixed, worst first: what goes wrong for a person using the product, where it is, and the suggested fix.
- One card for each time the quality bar was lowered, such as a test deleted or a limit loosened.
- The smaller suggestions as one card that can be opened.

**Every card works the same way:** swipe right to approve it, swipe left to leave it for later (it stays unread, and Garura keeps waiting), or type a change: an answer, an edit, or "send it back" with the reason.

## What the answers do

- "Fix it" sends the problem to `/fix-work`, with the card as its report.
- "Accept it" records the reason and who accepted it, and the next review does not raise it again.
- A lowered quality bar can only be accepted with an end date.

## Examples

- A clinic sends "a patient can move a visit into time off" to be fixed.
- A shop accepts a slow report until the end of the quarter, because the sale starts on Monday.

## Done when

- [ ] Every must-fix problem ends as fixed, or accepted with a name, a reason and, for the quality bar, an end date.
- [ ] No problem is shown twice when several reviewers found it.



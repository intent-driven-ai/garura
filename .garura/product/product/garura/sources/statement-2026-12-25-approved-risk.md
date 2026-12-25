# What was asked and approved for #1209

The issue: a person approves the approach to risky work, and the same run later asks them about the same risk again.

What a person needs:
- A risk they said yes to is not asked again in that piece of work, as long as what they approved has not changed.
- When it did change, the question says what is different from what they approved.

Must never: take an approval of one risk as a yes to another.

The design the product owner said "yes" to on 2026-12-25:
- The same risk is the same issue, the same command, and the same task (of /build-work) or reported defect (of /fix-work).
- Unchanged means these are word for word what was approved: the approach, what it must meet, the task or the defect's scope, the feature pages it covers, and what cannot be undone. A script compares them. Any difference, or any doubt, means the person is asked.
- The approach is compared, not the page: a page in other words is no reason to ask.
- When something changed, the page itself says when the person said yes, and what is different now.
- A run that is broken off and started again says when the person approved the approach, and goes straight to the tests.
- An old yes never lets a task or a fix end when its approach changed after the yes: the person is asked.
- With the doubt check off, the yes to the approach is recorded, with no findings to wait for.
- A yes counts only on the computer where it was given: on another computer the person is asked once more.
- The same risk in two tasks, or in /build-work and then in /fix-work, is asked for each: each has an approach of its own. The yes to a plan is no yes to an approach.
- On a run that is not broken off, nothing changes at standard and deep.

Example: a person approves "a cancelled visit is marked cancelled and its row stays", and the run breaks off. Started again with nothing changed, it says "You approved this on 25 Dec" and writes the tests. When the approach now deletes the row, the page says: "You said yes on 25 Dec. Then: its row stays. Now: its row is deleted for good."

Change only the pages this touches: the two features on doubting the approach to risky work (build-work and fix-work), and what must agree with them.

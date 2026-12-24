The product owner locked how the orchestrator groups and orders "Next" on 2026-12-24, in the session that orchestrates this work: "yes lock the groups and order, and tell 1199".

Why, in their words: "very small things done separately has a cognition cost and anything we can group we should. groups should be based on intent - capability."

Grouping.
1. Each issue has one home: the capability whose features it changes most, and the intent those features serve.
2. Issues with the same intent and the same capability are one group: one session, one design, one pull request, and a commit for each issue, so that one can be taken back alone.
3. At most 3 issues in a group. An issue with a large blast radius always stands alone.

Order. The first question that tells two groups apart decides.
1. Can it start now: "anything we can do in parallel truly is the right logic for can it start now". It can only when it shares no file with running work or with a group above it. A group waits until all its issues can start.
2. How badly it hurts, worst first: it stops a person's work, it breaks a promise, it wastes time or money, it annoys. A group hurts as much as its worst issue.
3. Its blast radius: "how much of code will it change", the issues of the group added up. The smaller goes first.
When all is equal the older goes first. The product owner can pin one to the top. A gap in the product model never decides; it becomes drift.

Shown as a tree: the intents are numbered, with an empty line between them; under each the capability with why it stands there, such as "stops, small, after #1198", then its issues with I C F. An intent stands where its best group stands. An intent is pink wherever it stands, in Now and in Next. In Next the numbered intents fade within one pink family, the first the strongest: "use same color family from high to low intensity". The capability is white. Why it stands there and its issues are grey. I C F keep their green and red. Light blue is only for work queued inside the tree of Now. A session's name starts with the numbers of its issues.

Where the rule lives: "this needs to be part of work intelligence and read by the orchestrator panel". The rule is a page of the project's own context, on the work intelligence shelf, so a project changes it without changing Garura. #1198 makes that shelf, so this part is built after #1198 has landed.

Ask the person about these three, because nothing they said settles them. The proposed answers are:
- When a project has no such page, or the page cannot be understood, the orchestrator uses the rule written here as Garura's own, and says on the panel which rule it used. A project's page replaces it whole.
- Two groups that would change the same file: the one that hurts more goes first, then the smaller, then the older, and the other waits for it.
- The executor follows one session and one issue, and a group is up to 3 issues in one session. For a group the executor shows its issues one below the other on its summary, and each opens on its own phases and tasks. Garura's commands work on one issue at a time and stay as they are, and Garura's page on managing work says one issue, one branch and one pull request, so that page is owed a change.

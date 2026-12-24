# Managing Work on Garura

How a change to Garura is filed, planned, built, reviewed and landed. Garura is built with its
own 11 commands, so this page follows them. Read it before you file or work an issue.

## One issue, one branch, one pull request

Every change has exactly one GitHub issue, one branch and one pull request off `main`.

- **The issue stays short.** Its title says the outcome, in the words of the person it helps, not
  the files it touches. Its body says what the change delivers and points to the plan on the
  branch. A defect says what was done, what was seen and what was expected.
- **The type goes in the issue's type field** (Bug, Chore or Feature), never as a title prefix such
  as `[Bug]`. The repository uses no labels for type.
- **The branch** is `feature/<n>-<slug>`, or `fix/<n>-<slug>` for a defect, cut from `main`.
- **The plan lives on the branch**, in `tasks/plan.md` (one block per task and checkpoint) and
  `tasks/todo.md` (the checklist). Every command that finishes a task ticks it there.

## The way through

1. **Shape it.** `/shape-work` finds the issue or opens it, cuts the branch, and writes the task
   plan and list: small tasks, the riskiest first, a checkpoint every two or three tasks. When a
   change alters what a command guarantees, its `reference/ice.md` changes first (the command
   standard, rule 1). A person approves the list
   before building starts.
2. **Build it.** `/build-work` does one task at a time, tests first, one commit per task; `/build-work
   auto` does them all after one approval. A defect goes through `/fix-work` instead: it proves the
   defect with a test that fails today, then fixes the cause.
3. **Merge it.** `/merge-work` commits what is left over, opens the pull request with `Closes #<n>`,
   and has it reviewed by reviewers who did not write the change. When they ask for changes it stops:
   `/fix-work`, then `/merge-work` again. When they approve, it lands the change on `main` only after
   a person's explicit yes, deletes the branch and closes the issue. Nothing reaches `main` any other
   way. `/review-work` does the review alone, without the merge. `/merge-work` also writes the change's line in
   `CHANGELOG.md`, the way `work-intelligence/release-notes.md` in this folder says.
4. **Validate it.** `/validate-work` runs the hidden eval and the quality lenses; each failure
   becomes a `/fix-work`.
5. **Learn from it.** `/learn-work` reads what was built and proposes what this project should know from now on: its
   standards, design, work intelligence and templates, the pages of the product model the work went ahead of, and ADRs.
   A person approves them on one page.

`/view-work` shows where any issue stands and which command comes next.

## Is it ready to work?

- **A task issue** is ready when it says what must be true when it is done, and what it will not
  touch.
- **A bug** is ready when it holds the steps that show it, what happened, and what should have
  happened.

An issue that fails this is not blocked on effort; it is blocked on being written. Finish
writing it first.

## Stay inside the issue

The issue sets the scope. Anything found along the way that is outside it (a bug next door, a
stale doc, a refactor that would be nice) is written down as a proposal in the run record or
the pull request, and becomes its own issue. It is never folded into the current change. A change
that stays inside its issue can be reviewed against it; one that wandered cannot.

## Who decides

- The builder never judges its own work. The verdict comes from reviewers and a hidden eval the
  builder never saw.
- Merging is a person's decision, made with the change in front of them.
- Accepting an ADR, approving a context update and signing off UAT are a person's acts too.

## Tracker notes that save an hour

- **Linking a child issue to a parent needs the internal id, not the issue number.** Passing the
  number fails with `403 Resource not accessible by integration`, which reads like a permissions
  problem and is not one. The id comes back on every create or update.
- **Issue types belong to the organization**, not the repository. Set them through the issue's
  type field, not a label.
- **Applying a label that does not exist creates it**, with no error. Read a label back after you
  apply it.

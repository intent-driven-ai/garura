# Bring the product model up to date with what #1206 built (2026-12-25)

The product owner's decision (2026-12-24), on whether one issue works in one repository at first: "yes. and if 1 issue needs multiple repos, then we spawn multiple executors, 1 per repo". And on the rest of the work (2026-12-25): "finsh 1206".

Change only the pages this makes untrue or incomplete. Name no technology and no file of Garura. What the product does now, on main since 2026-12-25:

1. **One issue in several repositories.** `/shape-work` writes one plan in Garura's home. Where several repositories are set, each task and each checkpoint names the one repository it works in, and the person approves that split with the plan, on the page they approve anyway. Garura then remembers which repositories the issue needs. The page fn-find-issue-folder still says that a second repository is "not built yet": that is over.
2. **A session has one issue in one repository.** The person names it with the command, `--code api`. A session builds only the tasks of its repository. A task that rests on a task of another repository waits, and the session says which one and of which repository. Two sessions on one issue never write in one file.
3. **The branch** of a repository is cut when its first task begins, from the newest base, and not when the plan is made.
4. **Done.** An issue closes when every repository it needs has landed. Until then a landing says which repository it still waits for. A request to merge says that it closes the issue only when no other repository waits.
5. **Work after a landing.** The same issue may go on: it gets a new copy from the newest base and a request of its own. An old landing never counts for the new work: that is reviewed and needs its own yes.
6. **After a landing** the copy goes, with its branch. One that holds something unsaved, or whose issue is not closed yet, stays, and the person is told why.
7. **Checking work.** `/validate-work` checks the copy, or, once that is gone, what landed, laid out in a folder of its own that goes away afterwards. A set-up command runs there too only after the person's yes to a line they were shown. Each repository gets its own verdict. A sign-off rests on the worst verdict of all repositories and names each that nobody checked.
8. **A test command for each repository.** The design may give a repository a test and a build command of its own, and that is the one that runs for it.
9. **A build that broke off** in the middle goes on where it stopped, with its half-done files.
10. **The design commands** (`/specify-product`, `/design-ux`, `/design-tech`) read the code of each repository where the team keeps it, as it stands there, and never change it.
11. **The orchestrator** opens one session for each repository of an issue, named by both, such as "#17 web-app: reset link", and compares its files only with work in the same repository. The panel names the repository beside the issue.
12. **An accepted finding** counts only for the repository whose request it was accepted on.
13. **A changelog line** is written only in a repository that keeps a changelog.

Where home and code are one folder, nothing of this changes anything.

Not part of this: the parts of #1199 (the two side panels) that still wait for a yes. Change those pages only where a line above makes them untrue.

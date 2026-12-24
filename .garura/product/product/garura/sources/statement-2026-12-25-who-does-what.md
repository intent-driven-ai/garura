The product owner's decision on who tests, reviews and lands a project's work, 2026-12-25, the words as typed in the session that runs this project's work.

1. Who tests, reviews and merges: "whose responsibility is it to do the test, and who is to do the review? That has always stayed with the executor. They have to finish their entire work. You are only orchestrating. Your testing and reviewing is not orchestrating. As a matter of fact, you shouldn't even be merging. All of that should stay in the executor itself."

2. Who reviews: "fresh reviews are needed so that we don't carry on the context. The executors can start reviewers, and maybe we need to add a role for reviewers in a way that they are specialized executors so that it can be called out."

3. The order and the conflicts: "Anything going on main is going to go through a pull request, right? There will be conflicts and stuff, and if conflicts happen, then those conflicts have to be resolved by the executor itself. Sure, there has to be an order which you can recommend, but if, let's say, the order is 1, 2, 3, 4, 5, for some reason 1 is just waiting on my input and I am not giving the answer, 2, 3, 4, 5 shouldn't be a blocker."

4. On the design of #1216, which was shown with the points below: "yes to all four, and yes to merge and install"
- Reviewers run inside the executor's session, as the four roles that exist: code, security, test coverage, fresh eyes.
- No script proves any more that the checks passed on the newest main; the executor's test run and the reviewers, who run the tests themselves, take its place.
- Work may start when running work changes the same files. The orchestrator says so, and the brief names the files and the branch.
- A standing yes in the notes does not skip the page of /merge-work, which has its own setting. The standing yes counts where work lands without /merge-work.
- Only work built on another's unmerged code waits. The panel says why: "Needs #7 on main: it is built on its code", violet while the work still builds, coral once it only waits.
- Both panels show a running review, as in "Review: code reviewer, 4 min" under its work.

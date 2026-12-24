# Design: an executor finishes its own work (#1216)

Approved by the product owner on 2026-12-25 ("yes to all four, and yes to merge and install").

Written by hand. /design-tech writes the design of a product and names no files, and the parts of the model this changes are still
proposed (business intent 36), so it cannot design this alone.

## What changes for a person

They say yes to a design in an executor's session, and that session takes the work all the way: build, tests, reviews, fixes, pull
request, merge, install, closing the issue. The orchestrator starts sessions, recommends an order and shows what waits on them. It no
longer tests, reviews or merges.

**Example.** #17 (cancel a visit) waits for an answer. #19 (show the address) is ready. The executor of #19 brings main in, resolves a
conflict, runs the tests its change touches and starts fresh reviewers. The panel shows under #19: "Review: code reviewer, 4 min". The
person types yes to the merge in that session, and it lands. #17 still waits, and held nothing up.

## The four decisions

1. Reviewers run inside the executor's session, as the four roles that exist: code, security, test coverage, fresh eyes.
2. `check_work.py` goes. No script proves any more that the checks passed on the newest main; the executor's test run and the
   reviewers, who run the tests themselves, take its place.
3. Work may start when running work changes the same files. The orchestrator says so, and the brief names the files and the branch.
4. A standing yes in the notes does not skip the page of /merge-work. That page has its own setting, `human.merge-work`. The standing
   yes counts where work lands without /merge-work.

## Also the person's word

Only work built on another's unmerged code waits. The panel says why: "Needs #7 on main: it is built on its code", violet while the
work still builds, coral once it only waits.

## Tried before building

A reviewer was started and looked up while it ran: Claude Code's own record of a session lists it with its start time, and the
record of the agent names its role. So both panels can show a running review.

## The tasks

- [x] The scripts: `check_work.py` goes, files that others change are told and not refused, `waits` keeps the reason, the tests are
      picked by the project's setting without a command's run
- [x] The brief, the way of working, S17 to S19 and S27
- [x] Both panels show a running review, and what waits says why
- [x] A test in which ready work lands while earlier work waits
- [x] ADR 084, the docs, the product model
- [x] Reviews by fresh agents, the tests the change touches
- [ ] The pull request, the merge, the install

## What the reviews changed

Three fresh reviewers read the change: code, security, test coverage. What they found and what was done:

- Work with no plan could not land the way the brief said, because /review-work and /merge-work do not take it (#1155). The brief now has a way for it.
- The brief said "opens the pull request" and "close the issues" with no condition. A push and a pull request now ask first where no yes covers them.
- An outsider could change their issue after the person read it. `--shown` now takes a digest of the text that was read.
- One unreadable line of the checks dropped all of them without a word. The hand-out now stops and names the line.
- The brief could leave out the very files both change. They now stand first, all of them.
- A yes that was taken back, or stood in a comment of the notes, counted. It no longer does.
- `--after` and "waits" said the same thing in two places. Only `waits` says that work is built on other work.

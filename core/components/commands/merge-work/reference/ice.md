# merge-work: intent, context, expectation

## Intent

Goal: take an issue's finished work from its branch to the base with one command and one yes, with nothing left
uncommitted and nothing landed that was not reviewed, and leave the checkout on the updated base, clean, with the
issue's branch gone. This is step 6 of doneness: merged.

Limits:
- It writes the change's changelog line, changes no earlier one, and commits only what belongs to the work. A file nobody can place is the person's to decide, and one that looks like
  a secret is never committed.
- It reviews by `/review-work`'s own steps, all of them, never one commit twice, and never fixes what a review finds.
- It merges only a change a script found ready: a verdict for the head commit with no must-fix finding left that a
  person has not accepted, or a person's approval, passing checks, no conflict, a branch up to date with its base, and
  every task in `<specs>/todo.md` ticked.
- Merging waits for the person (`human.merge-work`, on unless the project turns it off), on one page that also says how
  to take the change back and what a revert would not undo.
- It merges in the project's style (`merge-work.style`, squash when absent) and only the head commit that was checked, through scripts; it never force-pushes or rewrites history.

Fails if:
- a pull request was merged with failing or running checks, a conflict, an open task, no approval, or a must-fix finding
  no person accepted by its id and with a reason;
- work of the issue stayed uncommitted, or a stranger's file or a secret was committed without the person's word;
- a person who wanted to go on with a finding as it is found no way to, or was not told what to type;
- it merged while the stop was on and the person had not said an explicit yes;
- an error from the host left a merged pull request reported as failed, or a failed merge reported as merged;
- a record holds an empty or invented merge commit id, or a number or sign nobody wrote down;
- the branch survived a merge, here or on the remote, the issue stayed open, or any push carried a force flag.

## Context

- Who runs it: a developer or a tech lead, on the issue's branch, after `build-work` finished the tasks.
- What it reads: the uncommitted files, the issue's `<specs>`, the pull request on the host, git, `<arch>/DESIGN.md`, the feature
  pages' "Must never" lines, and the config.
- What it writes: commits of the work, the merge, the base pulled here, the branch deleted, the issue closed, the
  rollback plan, the changelog line, the approval, and its status and run record. It starts no agent of its own; the review starts `/review-work`'s.

## Expectation

- Scenario: S1 — no approving verdict, failing or running checks, a conflict, a must-fix finding no one accepted or an open task stops before merging; a verdict or an acceptance counts only as a marked comment of someone who may write to the repository, a verdict only for the commit it names, and an approval on the host only for the head commit, and one that does not count is named with the reason
- Scenario: S2 — a branch behind its base gets the base merged in and pushed, and the run waits until the checks pass again
- Scenario: S3 — with human.merge-work on, the person sees what will land, the verdict, what nobody checked, what is owed and the rollback plan, and the merge waits for their explicit yes
- Scenario: S4 — the merge uses the project's merge style, squash by default, and only the commit of the last ready check: with no such check, one that was not ready, one of an older head, or no yes on record while the stop is on, the merge itself refuses
- Scenario: S5 — a host error during the merge is recovered by re-reading the pull request's state, and the real merge commit id is recorded
- Scenario: S6 — after the merge the base is checked out and pulled, the branch is deleted here and on the remote, and the issue is closed when the merge did not close it, on a tracker that shows each write first by the lines the page showed, or after a yes of its own when no page was shown; the merge stands and is on record whatever the tracker answers, and what is still owed there is named; a branch with commits that did not land is kept and named, the remote branch is left alone when the pull request comes from a fork, and the base and the default branch are never deleted
- Scenario: S7 — never force-pushes, at any step
- Scenario: S8 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in runs/approvals.md at each, and the merge, its commit id and the yes stay on record
- Scenario: S9 — a re-run on a pull request already merged does no second merge and finishes the tidy-up
- Scenario: S10 — in a project with no git remote the pull request is merged here with git, its issue closed and its branch deleted, and the skipped remote steps are named in one line
- Scenario: S11 — run records, or this change's one changelog line under Unreleased and its heading, committed after the verdict keep the approval standing; a later commit that changes anything else needs a new review
- Scenario: S12 — at summary and full, a run that skipped a step, or whose stop the person neither answered nor switched off, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S13 — with human.merge-work on, the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is, with the rollback command and links to the change, and with one line when the issue has no notes, which stops nothing
- Scenario: S14 — when only the review's must-fix findings stand in the way, the page lists each and the two ways on, fix or accept, and says what to type; an answer that names the findings and a reason records the acceptance and the merge goes on with them owed; a plain "approved" accepts nothing; a quality guard that was off is on the page as owed
- Scenario: S15 — the command holds the workflow, its one stop and the rollback plan: scripts commit the work by rule, write the question about the files nobody can place and write the page, so it reads no page of the context, none is copied and no gatherer starts; only the changelog's script asks the context
- Scenario: S16 — before the yes the page, and after the merge one file in the issue's committed records and a comment on the pull request, say when to roll back (two to four signs from the design or the "Must never" lines), how (the exact steps, with the real merge commit), what a revert does not undo (what a script flagged, with what else to do or "not known: decide before you merge"), and how long it takes or "not measured"
- Scenario: S17 — every uncommitted and untracked file is placed by a script: the work's own are committed in sensible groups before the review, the ones nobody can place are asked about once, in one question of at most 60 words a file with a proposed answer, a secret or an environment file is named and stops the run, what a person leaves out is back after the merge and never over a newer edit of theirs, and the tree is clean at the end
- Scenario: S18 — a head with no approving verdict is reviewed by /review-work's own steps, as a run of its own with its record and its limits; a head that is approved or whose findings were accepted is not reviewed again, and the run says so
- Scenario: S19 — when the review asks for changes the run lands nothing and fixes nothing: it says what must be fixed and the next command, and goes on only with each finding accepted by name
- Scenario: S20 — a script writes the change's line under Unreleased before the review, in the words and shape the project's page on release notes gives, asked from the context, else the issue's title; a project with no changelog gets one, a line the work wrote is kept, a change no user notices gets none with the reason; the page shows it and the person's own words replace it; two branches that each added a line keep both
- Scenario: S21 — with the code in a repository of its own, the change lands on that repository's host, the records and the rollback plan stay in Garura's home, a changelog line is written only where the team keeps a changelog, and the copy goes with its branch once the work landed; one that holds something unsaved is kept and named, the issue closes only when every repository it needs has landed, and the team's own folder is never touched

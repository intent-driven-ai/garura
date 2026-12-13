# merge-work: intent, context, expectation

## Intent

Goal: land an issue's reviewed pull request on its base, safely and on the record, and leave the
checkout on the updated base with the issue's branch gone. This is step 6 of doneness: merged.

Limits:
- It merges only a pull request a script found ready: a review-work verdict for the head commit with
  no must-fix finding left that a person has not accepted, or a person's approval, passing checks, no conflict, a branch up to date with its
  base, and every task in `tasks/todo.md` ticked.
- Merging to the base waits for the person (`human.merge-work`, on unless the project turns it
  off). The person sees what will land and the command that rolls it back.
- It merges in the project's style (`merge-work.style`, squash when absent), and only the head
  commit that was checked.
- Git and the tracker are reached only through scripts and the shared tracker client.
- It never force-pushes and never rewrites the history of a branch.

Fails if:
- a pull request was merged with failing or running checks, a conflict, an open task, no approval,
  or a must-fix finding no person accepted by its id and with a reason;
- a person who wanted to go on with a finding as it is found no way to, or was not told what to type;
- it merged while the stop was on and the person had not said an explicit yes;
- an error from the host left a merged pull request reported as failed, or a failed merge
  reported as merged;
- the run record holds an empty or invented merge commit id;
- the branch survived a merge, here or on the remote, or the issue stayed open;
- any push carried a force flag.

## Context

- Who runs it: a developer or a tech lead, on the issue's branch, after `review-work` approved.
- What it reads: the pull request on the host (state, verdict comments, approvals, checks,
  merge state), git (the branch, its base, the remote), `tasks/todo.md`, and
  `.garura/core/config.yaml` (`human.merge-work`, `merge-work.style`, the platform).
- What it writes: the merge on the host, the base pulled here, the branch deleted here and on
  the remote, the issue closed when the host did not, the run's status (local) and its run record
  (committed on the base).
- It starts no agent: nothing here needs judgment that must stay unseen.

## Expectation

- Scenario: S1 — no approving verdict, failing or running checks, a conflict, a must-fix finding no one accepted or an open task stops before merging
- Scenario: S2 — a branch behind its base gets the base merged in and pushed, and the run waits until the checks pass again
- Scenario: S3 — with human.merge-work on, the person sees what will land and the rollback command, and the merge waits for their explicit yes
- Scenario: S4 — the merge uses the project's merge style, squash by default, and only the checked head commit
- Scenario: S5 — a host error during the merge is recovered by re-reading the pull request's state, and the real merge commit id is recorded
- Scenario: S6 — after the merge the base is checked out and pulled, the branch is deleted here and on the remote, and the issue is closed when Closes #n did not
- Scenario: S7 — never force-pushes, at any step
- Scenario: S8 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in runs/approvals.md at each, and the merge, its commit id and the yes stay on record
- Scenario: S9 — a re-run on a pull request already merged does no second merge and finishes the tidy-up
- Scenario: S10 — in a project with no git remote the pull request is merged here with git, its issue closed and its branch deleted, and the skipped remote steps are named in one line
- Scenario: S11 — run records committed after the verdict keep the approval standing; a later commit that changes anything else needs a new review
- Scenario: S12 — at summary and full, a run that skipped a step, or whose stop the person neither answered nor switched off, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S13 — with human.merge-work on, the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is, with the rollback command and links to the change
- Scenario: S14 — when only the review's must-fix findings stand in the way, the page lists each and the two ways on, fix or accept, and says what to type; an answer that names the findings and a reason records the acceptance and the merge goes on with them owed; a plain "approved" accepts nothing; a quality guard that was off is on the page as owed
- Scenario: S15 — no step reads a practice page, so the manifest's context block is empty and no gatherer starts

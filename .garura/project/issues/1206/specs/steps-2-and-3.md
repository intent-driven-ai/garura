# Steps 2 and 3 of #1206, planned against feature/1203-issues-in-jira as it stood on 2026-12-24

## Step 2: one function decides how an issue is named (#1207)

`issue_id.said_in(place, issue)` gives the text that names the issue in one repository, or "" when nothing there means it. It asks the
home's settings where the issues are, and the place where the text goes:

| Issues are | The text goes to | Commit | Request | Title |
|---|---|---|---|---|
| in Jira | any code | `Issue: PAY-123` | `Issue: PAY-123` | `(PAY-123)` |
| on GitHub or GitLab, in the repository the text goes to | that repository | `Issue: #12` | `Closes #12` | `(#12)` |
| on GitHub or GitLab, in another repository | the code | nothing | nothing | nothing |
| files, and the repository has a git host | the code | nothing | nothing | nothing |
| files, and no git host at all | this machine | `Issue: #12` | `Closes #12` | `(#12)` |

"The same repository" is `where.same_remote` of the tracker's own address and of the repository's, never its name alone. Whoever writes
the text passes "" on; no script falls back to a number of its own.

**Writes into the code or onto its request, so it asks the function:**

| Script | What it writes |
|---|---|
| `fix-work/scripts/fix_run.py` | `commit`: the line `Issue:`; `check_commit`: wants the name only where there is one; a finding's subject ends with `(F3)` alone where there is none |
| `build-work/scripts/task_step.py` | `Step.commit`: the line `Issue:` |
| `merge-work/scripts/left_behind.py` | the tail of each subject, two places |
| `merge-work/scripts/changelog.py` | `{ref}` of the line in the team's changelog, and the commit's subject |
| `review-work/scripts/pr_body.py` | the title's tail, and the last line (`issue_id.closing`) |
| `review-work/scripts/merge_findings.py` | the heading of the comment |
| `review-work/scripts/self_review.py` | "Commits are clean": asks for the name only where there is one |
| `validate-work/scripts/verdict.py` | the heading of the comment on the request |
| `_shared/rollback.py` | the rollback plan posted on the request |
| skills `commit-files`, `open-pr` | take the line they are given, which may be empty |

**Commits Garura's own files, so it asks for the home:** `resolve_issue.py` (`commit_docs`), `review_run.py` (`keep`), `lens_run.py`
(`keep`), `merge_run.py` (`record`), `accept_findings.py`. In one folder the home is the code, so the same rule holds.

**Reads an issue out of a commit or a request, so it reads the record first:** `collect_lessons_input.py` (`commits_of_issue`, `named`,
`belongs`, `prs_of_issue`), `merge_run.py` (`issue_of`), `findings.py` (`pick`), `review_record.py` (which finding a commit fixed),
`view.py` (`find_pr`), `tracker.py` (`find_prs`), `local_tracker.py` (`Closes #n` in a request kept as a file).

Because a local issue on a git host is named in no commit any more, step 2 also keeps the record in one folder: `where.keep` writes
`<evidence>/code/<repository>.json` there too, under the name `code`, from the moment a commit names no issue. Where a commit names the
issue nothing is written, so a project on GitHub sees no change.

Not touched: the pages, plans, notes and replies in the home, which always show the issue as the person knows it.

## Step 3: /fix-work, /review-work and /view-work with the code apart

**Shared, first**
- `run_check.py`: `start` takes `--code`, asks `where.find`, prints `home`, `code` and the line `where` for the person; `Run.work` is
  `place.work(command)`; the commits it proves are those of the code. At its end `check` calls `where.leave`.
- `agent_brief.py`: a part "Where you work": the home, the copy, that a file of the code is named from the copy, that commands run in it.
  `changed_since` (`--base`) reads the copy. The limits hold for paths in `.garura/copies/<issue>/<repository>/` as they do from the root.
- `handoff.py`: `changed_since` gives the code's changes from the copy, and the home's from what the session record shows the agent wrote.
  Another change in the home is a note, never a fault.
- `session_reads.py`: gives the paths an agent wrote, beside those it opened.
- `floor_guard.py`, `pick_tests.py`, `ramp_tests.py`, `secret_check.py`: folders by `where.arguments`; the quality bar and the design are read from
  the home, the diff and the tests from the code.
- `tracker.py`: `read_config` takes a place, and then `platform`, `owner`, `name` and `host` of requests are those of the repository's entry
  and `gh` or `glab` is run in the copy. Issues stay where the home's settings say.

**/fix-work**: `fix_run.py branch --cut` becomes `where.open_copy`, with the branch named by the key, or with no id where the id means
nothing; `fix_common.py`, `check_scope.py`, `check_analysis.py`, `run_tests.py`, `guard_check.py`, `restore_bar.py` and `findings.py` work in the
copy and read `<product>` and `<arch>` from the home; `commit` refuses Garura's files (`where.not_the_teams`), records the commit
(`where.keep`), and commits the notes in the home, alone, on the branch the home is on. The analysis names the repository of the cause: when
that is another than the run's, the run stops and says which to start.

**/review-work, with #1155**: `precheck.py` and `pr_body.py` take a fix with no plan and no task list: the body comes from the issue, the cause and the
fix's commit, and the reported defect is what the change must meet; `reviewer_inputs.py` takes the diff from the copy and the pages from the home;
`open_pr.py` pushes from the copy and opens the request on the repository's own host; `where.keep` records its number; `review_run.py keep`
commits in the home. The depth comes from what the fix touches, not from "no task list".

**/view-work**: `view.py` finds the issue by `where.issue_of_session` when none is typed, the request and the commits from the record, and shows
a line for each repository the issue needs: its branch, its request, landed or not. A fix with no plan is no longer sent to `/shape-work`.

**The rule for the linter** comes in this step, with the scripts still to change (steps 4 to 6) listed in it; the list only gets shorter.

**Tests, each seen to fail first:** the table above, a row each; no number reaches a host it means nothing on; two executors at once, and neither
is judged by the other's change; a run in one folder is the same as before; a fix with no plan from report to open request, in one folder and
apart; a run stops on each wrong folder before it changes anything.

## Added by the reviews of step 1

- **Step 3** wires the yes to a repository's `setup` line: `open_copy` raises `NeedsYes`, the command shows its line and the repository, and after
  the person's typed yes (checked in the session, as `run_check.py stop` checks one) calls `allow_setup`.
- **Step 4** settles work that goes on after a landing: the record still holds the old request's number and the branch that was deleted.
- **The install's step** tries `worktree.bgIsolation` in `.claude/settings.local.json` first, since `.claude/settings.json` reaches everybody's
  clone of the home. An executor may not write `.garura/core/config.yaml` or `.claude/settings*.json`.
- **The product pages** do not say yet that a set-up line waits for a yes, that a copy with an environment file is kept, and that a remote with a
  login is refused. The product manager adds them with step 3, and the product owner confirms them.

# Design (approved 2026-12-24): a team keeps its issues in Jira and uses the same Garura commands on them (#1203)

## A real day
1. Dana types `/fix-work reset link never expires`. Garura shows the bug it wants to file; Dana says yes, and Jira opens PAY-123.
2. The fix is built on `fix/PAY-123-reset-link-never-expires`, with its notes in `.garura/project/issues/PAY-123/`.
3. `/review-work` opens the pull request on the team's git host.
4. `/merge-work` shows its usual page and one line more: PAY-123 moves to Done, with a comment naming the merge. After the
   yes it merges, and then Jira is updated.

Azure DevOps and Linear keep the "not built yet" line. Jira Data Center is not built: `acli` works with Jira Cloud only.

## What a team lead sets
```yaml
tracker:
  platform: github     # pull requests; issues too when the next line is absent
  issues: jira         # new
jira:
  site: https://your-team.atlassian.net
  project: PAY
  done: Done           # the state a finished issue moves to; Done when nothing is set
```
A project without `tracker.issues` works as before.

## Signing in and reaching Jira
Each person installs `acli` and runs `acli jira auth login --web` once. Garura never asks for, sees or keeps a token. Every call
goes through `acli` from one file, `jira_tracker.py`, because Atlassian plans to replace `acli` one day. When `acli` is signed in
to another site than the settings name, Garura stops.

## Keys instead of numbers
One file, `issue_id.py`, knows what an issue's id looks like. Only the project's own key counts, so UTF-8 is never an issue.

| | GitHub, GitLab, local | Jira |
|---|---|---|
| Branch | `fix/12-reset-link` | `fix/PAY-123-reset-link` |
| Folder | `issues/12/` | `issues/PAY-123/` |
| Commit | `Issue: #12` | `Issue: PAY-123` |
| Pull request's last line | `Closes #12` | `Issue: PAY-123` |

33 scripts assume a number, in about 157 lines; the context tool takes only numbers too.

## Each action
- Read and search: the project's issues. A new issue can take seconds to minutes to show in search.
- Create: Bug; Story for a feature; Task for a chore, and Task where the project lacks the type. Labels carry over.
- Text: Markdown becomes Jira's document format. A description is never rewritten; the link to the plan is a comment.
- A verdict on a Jira issue counts only for the person who posted it: Jira tells nobody else who may write.
- Close: the issue moves to the state `done` names. When Jira refuses, it stays open and one line says so.

## Writes
No script writes to Jira. The client prepares the text and hands back the `acli` line; the command shows both, and runs the line
in plain sight after the person's yes, so a person's own ask rules catch it. Every write waits for a yes, by default. The
command then runs its script again, which looks in Jira whether the write is there, so nothing is written twice.

## When Jira refuses
One plain line each: not signed in, no right, a field the project requires, no way to done, a site that does not answer. When it
happens after a merge, the merge stands and the reply says what is still owed in Jira.

## Order of the build, each step landing alone
1. The key rule, on `feature/1203-issue-keys`: no change on GitHub, GitLab or local files.
2. The setting, and reading.
3. Writing.
Way back: remove `issues: jira`.

## Tests
A made-up `acli` proves the calls, the refusals, the retries and that nothing is written without the line. Only a real site proves
what `acli` prints, the formatting and the team's workflow: the product owner's own trial, one small bug from `/fix-work` to
`/merge-work` in a practice project.

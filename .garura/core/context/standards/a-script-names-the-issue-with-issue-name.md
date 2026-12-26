---
id: standards/a-script-names-the-issue-with-issue-name
title: A script names the issue with issue_name.py
conditions:
  part: a script that writes a commit, a pull request or a comment
evolve_when: Every issue has an id that means the same in every repository.
provenance: learned:1206
seen_on: #1206, #1207
---

# A script names the issue with issue_name.py

## Topic

How a script writes the issue into a commit, a pull request or a comment.

## Conditions

- part: a script that writes a commit, a pull request or a comment

## Recommendation

In Garura, the issues may be in one place and the code in another. `_shared/issue_name.py` says how a text names its issue, and gives an empty text where the reader could not follow the number:

| Call | Gives | Use it for |
|---|---|---|
| `issue_name.said(issue, home, place)` | `#12` or `PAY-123` | a name inside a sentence |
| `issue_name.line(...)` | `Issue: #12` | the last line of a commit |
| `issue_name.closing(...)` | `Closes #12`, or `Issue: PAY-123` | the last line of a request |
| `issue_name.tail(...)` | ` (#12)` | the end of a title or a subject |
| `issue_name.run_of(...)` | ` for #12` | the commit of a run's records |

- Pass `place` when the text goes to the team's repository. Leave it out when it stays in the home.
- Build the sentence so that it reads well when the name is empty.
- Never put `#` before a number yourself, and never write `issue_id.shown` or `issue_id.closing` into a commit or a request. `test_no_script_writes_an_id_into_a_commit_or_a_request_by_itself` refuses the known forms.
- To find the work of an issue later, read the commits the record in the home holds. A commit may name no issue.

## Rationale

A key such as PAY-123 means the same everywhere. A number does not: `#12` in the team's repository on GitHub is that repository's own issue 12. Before this work the number was always written.

## Evolve when

Every issue has an id that means the same in every repository.

## Provenance

learned from #1206

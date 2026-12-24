# Feature: Name an issue only where its id means something

Recommended: R84, from the person

Serves: bi-36   ·   Stage: confirmed - 2026-12-24

## Intent
A commit or a request names its issue only where a reader can follow the id, so no number points nowhere [1].

## Context
- Who: the product, for every command that writes to the code (A10) [1].
- Depends on: A10, A18, A19, Q29.
- Read first: bi-36; the capability's rules; fn-choose-where-work-is-kept.
- Out of scope: finding the commits again (fn-find-issue-commits).

## Expectation
- What the person sees and enters: nothing; the id stands, or not, in the branch, the commits and the request [1].
- When it is refused: never.
- What the product keeps: nothing here (fn-find-issue-commits) [1].
- What it sends: to the code, the issue's key, its number, or no id [1].
- Rules:
  - Issues in Jira: the key, such as PAY-123 [1] [2].
  - An issue on GitHub or GitLab, in the same repository as the code: its number [1].
  - Otherwise no id; with home and code apart, the branch then has none either [1].
  - In one folder the branch keeps the number, because Garura finds the issue by it (A18, Q29).
  - This one rule decides for commits, titles, texts of requests and comments [1]; "#<n>" on another page means the id it gives (A19).
  - A project with local issues and a git host stops writing #1 there [1]. With no git host the number stays: it points at nothing else (A18, Q29).
- Acceptance criteria:
  - Given PAY-123 in Jira, when its fix is committed, then the branch is fix/PAY-123-<a few words> and the commit says "Issue: PAY-123" [2]
  - Given issue 42 on GitHub in the repository of the code, when its work is committed, then the commit names #42 [1]
  - Given one folder, issues kept as files and code on GitHub, when work is committed, then the commit has no number, and the branch keeps it [1] (A18)
  - Given home and code apart and an id that means nothing there, when a branch is cut, then it has no number [1]
  - Must never: a commit or a request on a host holds a number that is no issue, or another issue, of that repository [1]
  - Must never: a commit and its request follow different rules [1]
- Example: A clinic keeps issues on GitHub in the home's repository and code in another: the commit names no issue, and the home knows which it was.

## Sources
- [1] document: design-2026-12-24-code-apart.md:80-83
- [2] document: design-2026-12-24-code-apart.md:10

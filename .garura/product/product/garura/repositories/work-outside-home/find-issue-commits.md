# Feature: Find an issue's commits

Recommended: R90, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
Every command finds the commits and the request of an issue, in each repository it needs, though the commits may not name it [1].

## Context
- Who: the product, for /learn-work, /view-work and /merge-work, typed by a developer [1].
- Depends on: A10, A42, A45, A60.
- Read first: bi-37; the capability's rules; fn-name-issue-where-id-means.
- Out of scope: what is learned from the commits (C10); every request of an issue in one repository (fn-find-issue-pull-requests).

## Expectation
- What the person sees and enters: an issue's number or key; the home already knows its commits [1].
- When it is refused:
  - Reach the code > not there
  - Reach the code > another repository's clone
- What the product keeps: for each repository of the issue: its branch, base, start, commits, request and landing (DATA.md, An issue's part in one repository) [2].
- What it sends: nothing.
- Rules:
  - What the home keeps is committed there, and names no folder of anyone's machine [2].
  - /learn-work, /view-work and /merge-work read the commits and the request from the home [1], never by a branch's number (A45).
  - /view-work shows, for each repository the issue needs, the branch, the request and whether it landed [5].
  - An issue is done when every repository it needs has landed; a commit after a landing opens that repository again [3] [4]. The issue closes when the last has landed; when it needs several, no request's own words close it (A42).
- Acceptance criteria:
  - Given commits that name no issue, when /learn-work runs for the issue, then it reads exactly those commits [1]
  - Given an issue in web-app and api, when /view-work shows it, then the branch, the request and the landing of both show [5]
  - Given web-app landed and api not, when the issue is asked for, then it is not done, and still open [3] [4] (A42)
  - Given a commit in web-app after it landed, when the issue is asked for, then web-app is open again [4]
  - Must never: a commit the home does not keep for the issue is counted as its own [1]
  - Must never: a folder of a person's machine stands in what is committed [2]
- Example: PAY-140: web-app landed on Monday, api on Wednesday; the issue is done on Wednesday, and /learn-work reads the commits of both.

## Sources
- [1] document: design-2026-12-24-code-apart.md:80-83
- [2] document: design-2026-12-24-code-apart.md:35
- [3] person: statement-2026-12-24-code-apart.md:24-25
- [4] document: design-2026-12-24-code-apart.md:44
- [5] document: statement-2026-12-25-what-the-reviews-settled.md:22

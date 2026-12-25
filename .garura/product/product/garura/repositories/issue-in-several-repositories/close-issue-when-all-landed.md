# Feature: Close the issue when its last repository has landed

Recommended: R92, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
An issue counts as done only when every repository it needs has landed, and each landing says what is still missing [1] [2].

## Context
- Who: the product, when a developer's /merge-work lands one repository (A10) [2].
- Depends on: A10, A42, A73.
- Read first: the capability's rules; fn-tidy-up-after-merge; fn-find-issue-commits.
- Out of scope: how a request is merged (C8).

## Expectation
- What the person sees and enters: on the merge's page and after it, that the issue closes, or that it stays open and for which repository [2].
- When it is refused:
  - Close the issue > another repository waits
- What the product keeps: the landing of each repository [2].
- What it sends: the close of the issue, at the last landing [2].
- Rules:
  - A request says that it closes the issue only when no other repository waits [2]; else it names the issue, where the id means something (A42).
  - Each repository lands by itself; none waits for the other to land (A73).
- Acceptance criteria:
  - Given PAY-140 in web-app and api, when web-app lands first, then the issue stays open and the person reads that api has not landed [2]
  - Given api then lands, when its merge ends, then the issue is closed [1] [2]
  - Given api has not landed, when web-app's request opens, then it does not say that it closes the issue [2]
  - Given web-app has landed, when api's request opens, then it says that it closes the issue [2]
  - Must never: an issue is closed while a repository it needs has not landed [1] [2]
  - Must never: a landing leaves out a repository that still waits [2]
- Example: web-app lands on Monday: "PAY-140 stays open: its work in api has not landed yet." On Wednesday api lands, and PAY-140 closes.

## Sources
- [1] person: statement-2026-12-24-code-apart.md:24-25
- [2] person: statement-2026-12-25.md:10

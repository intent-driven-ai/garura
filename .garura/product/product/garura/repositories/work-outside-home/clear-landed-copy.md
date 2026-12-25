# Feature: Clear the copy of landed work

Recommended: R87, from a document

Serves: bi-37   ·   Stage: proposed

## Intent
An executor's copy goes with its branch once its work landed and its issue is closed, and never takes with it what nobody can make again [6] [2].

## Context
- Who: the product, when a developer's /merge-work ends (A10) [1]. Proposed by the builder [3].
- Depends on: A10, A55, A62, Q47.
- Read first: the capability's rules; fn-give-executor-own-copy.
- Out of scope: the branch on the host (fn-tidy-up-after-merge).

## Expectation
- What the person sees and enters: which build folders went with the copy [2], or why it is kept [4].
- When it is refused:
  - Clear a copy > unsaved or unpushed work
  - Clear a copy > files nobody can make again
  - Clear a copy > the issue is not closed
- What the product keeps: the copy, unless removed [1].
- What it sends: nothing.
- Rules:
  - It stays while the issue is not closed yet, also when only another repository waits [6] (Q47); the next /merge-work there clears it (A62).
  - It is kept when it holds a file git does not know that neither the set-up nor a build tool made, or a changed secret file of the set-up [2] [4].
  - What a build tool made, such as node_modules or dist, goes with the copy, and its folders are named [2] [4].
- Acceptance criteria:
  - Given a closed issue's landed copy with nothing unsaved, when /merge-work ends, then it is gone, and its branch with it [6]
  - Given a landed copy with a build's folder, when it is cleared, then both are gone and the folder is named [2]
  - Given a landed copy with a password file somebody put there, when it is cleared, then it is kept and the file is named [2]
  - Given a landing whose issue did not close, when /merge-work ends, then the copy stays and the person reads why [6]
  - Given an issue in web-app and api, when web-app alone landed, then its copy stays [6] (Q47)
  - Must never: a copy with unsaved or unpushed work is removed [1]
  - Must never: a file that neither git, the set-up nor a build tool can give back is removed [4]
- Example: PAY-123 lands and closes. Its copy goes, and the folder "dist" with it. PAY-130's holds a local database, so it stays.

## Sources
- [1] document: design-2026-12-24-code-apart.md:7-12
- [2] document: statement-2026-12-25-what-the-reviews-settled.md:10-11
- [3] document: clarifications-2026-12-25.md:20-21
- [4] document: clarifications-2026-12-25.md:23-25
- [6] person: statement-2026-12-25.md:12

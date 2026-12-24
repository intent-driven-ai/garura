# Feature: Clear the copy of landed work

Recommended: R87, from a document

Serves: bi-37   ·   Stage: proposed

## Intent
An executor's copy goes once its work landed in its repository, and never takes with it what nobody can make again [1] [2].

## Context
- Who: the product, when a developer's /merge-work ends (A10) [1]. Proposed by the one who builds it, not asked for by the product owner [3].
- Depends on: A10, A55, A62.
- Read first: the capability's rules; fn-give-executor-own-copy.
- Out of scope: the branch and the issue after a merge (fn-tidy-up-after-merge).

## Expectation
- What the person sees and enters: nothing to enter; they read which build folders went with the copy [2], or why it is kept [4].
- When it is refused:
  - Clear a copy > unsaved or unpushed work
  - Clear a copy > files nobody can make again
- What the product keeps: the copy, when it is not removed [1].
- What it sends: nothing.
- Rules:
  - The issue's other repositories do not hold it back [5].
  - It is kept when it holds a file git does not know that neither the set-up nor a build tool made, whatever its name, or a secret file of the set-up that was changed since [2] [4].
  - What a build tool made, such as node_modules or dist, goes with the copy, and its folders are named [2] [4].
- Acceptance criteria:
  - Given a landed copy with nothing unsaved, when /merge-work ends, then it is gone [1]
  - Given a landed copy with a build's folder, when it is cleared, then both are gone and the folder is named [2]
  - Given a landed copy with a password file a developer put there, when it is cleared, then it is kept and the file is named [2]
  - Given a secret file of the set-up that a developer changed, when it is cleared, then it is kept and named [4]
  - Given an issue in web-app and api, when web-app alone landed, then its copy there is cleared [5]
  - Must never: a copy with unsaved or unpushed work is removed [1]
  - Must never: a file that neither git, the set-up nor a build tool can give back is removed [4]
- Example: PAY-123 lands. Its copy goes, and the developer reads that the folder "dist" went with it. PAY-130's copy holds a local database she filled, so it stays.

## Sources
- [1] document: design-2026-12-24-code-apart.md:7-12
- [2] document: statement-2026-12-25-what-the-reviews-settled.md:10-11
- [3] document: clarifications-2026-12-25.md:20-21
- [4] document: clarifications-2026-12-25.md:23-25
- [5] document: clarifications-2026-12-25.md:15

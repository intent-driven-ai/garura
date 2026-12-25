# Feature: Read the code of each repository while designing

Recommended: R85, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
The product model, the screens and the technical design rest on the code as the team has it, and reading it changes nothing there [1].

## Context
- Who: a product owner, a designer or a tech lead, who types /specify-product, /design-ux or /design-tech in the home [1].
- Depends on: none.
- Read first: the capability's rules; fn-say-where-code-is; fn-stop-on-wrong-code-folder.
- Out of scope: a copy for the work, which only building and fixing make (fn-give-executor-own-copy).

## Expectation
- What the person sees and enters: nothing more than without repositories.
- When it is refused:
  - Reach the code > not there
  - Reach the code > not a repository
  - Reach the code > another repository's clone
- What the product keeps: the model, the screens and the design, in the home [2].
- What it sends: nothing.
- Rules:
  - Each repository that is set is read in the folder where the team keeps it, as it stands there [1].
  - Nothing there is changed: no file and no branch [1].
- Acceptance criteria:
  - Given web-app and api set, when /design-tech runs, then the technology each already uses is read from its own folder [1]
  - Given a folder that stands on a branch of the team, when a design command reads it, then it reads that branch as it stands [1]
  - Must never: a design command changes a file or a branch of the team's folder [1]
  - Must never: a page of the model, the screens or the design is written into the code [2]
- Example: Priya types /design-tech for the shop. It reads web-app and api beside the home, and both folders are as she left them.

## Sources
- [1] person: statement-2026-12-25.md:16
- [2] person: statement-2026-12-24-code-apart.md:12

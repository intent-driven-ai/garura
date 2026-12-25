# Feature: Check the work of each repository

Recommended: R92, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
A person can have the work of each repository checked, before or after it landed, and gets one verdict for each [1].

## Context
- Who: a tester, a tech lead or a developer, who types /validate-work in the home (A10) [1].
- Depends on: A10, A54, A67.
- Read first: the capability's rules; fn-give-verdict-by-rule; fn-allow-setup-command.
- Out of scope: what each lens checks (C9); the sign-off (fn-rest-sign-off-on-worst-verdict).

## Expectation
- What the person sees and enters: the issue and the repository; the set-up line, when nobody on this machine said yes to it; then the verdict of that repository [1].
- When it is refused:
  - Check a repository's work > nothing was built there
  - Check a repository's work > the set-up line has no yes
  - Check a repository's work > its set-up failed
- What the product keeps: one QA verdict for each repository of the issue [1].
- What it sends: the verdict, as one comment (C9).
- Rules:
  - The copy is checked while it is there; else what landed, laid out in a folder of its own [1].
  - That folder goes away after the check [1].
  - The set-up line runs there only after the person's yes to that line, which they were shown [1]; a yes already given on this machine holds (A54).
- Acceptance criteria:
  - Given a copy that is still there, when checked, then the work in the copy is checked [1]
  - Given a copy that is gone, when checked, then what landed is laid out and checked, and its folder is gone afterwards [1]
  - Given a set-up line nobody allowed, when what landed is to be checked, then the line is shown and does not run before the yes [1]
  - Given PAY-140 in web-app and api, when both are checked, then each has its own verdict [1]
  - Must never: a verdict on web-app is shown as the verdict on api [1]
  - Must never: the check leaves its folder behind [1]
- Example: PAY-140 landed in both and its copies are gone. Noor types /validate-work PAY-140 --code api, says yes to the line shown, and reads "pass" for api.

## Sources
- [1] person: statement-2026-12-25.md:13

# Feature: Name the pages whose cited lines changed

Serves: bi-38   ·   Stage: confirmed - 2026-12-21

## Intent
The owner learns which pages of a model written from code may no longer say what the product does, because the lines they cite changed since the commit each page records.

## Context
- Who: a product owner, at any time after a run from code [1].
- Depends on: none.
- Read first: Write one capability from its code.
- Out of scope: rewriting the pages it names.

## Expectation
- What the person sees and enters: they ask for it for one product; they see each page named, the source, and why: the lines changed since the commit, or the page records no commit that holds the file [2].
- When it is refused:
  - nothing is refused
- What the product keeps: nothing [2].
- What it sends: nothing.
- Rules:
  - A person's answer, and a document outside every repository, are never compared [2].
  - A page whose cited file is gone, or now ends before the cited line, is not named: suspected defect D1 [2].
- Acceptance criteria:
  - Given no cited line changed, when it runs, then it names no page [2] (proven by [3])
  - Given a change to a file no page cites, when it runs, then it names no page [2] (proven by [3])
  - Given a cited line changed, when it runs, then it names that page, saying the lines changed since its commit [2] (proven by [3])
  - Must never: it names a page whose cited lines are unchanged [2] (proven by [3])
  - Must never: it changes a page [2] (not proven by a test)
- Example: a shop's payment rule now tries once more; the order page that cites it is named.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/specify-product/SKILL.md:144-145
- [2] code: garura:core/components/commands/specify-product/scripts/from_code.py:1174-1189
- [3] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:381-391

# Feature: Write the model of an existing product from its code

Serves: bi-38   ·   Stage: confirmed - 2026-12-30

## Intent
The owner first approves a map of what a user or another system can reach today; each approved capability is then written by a new author, every claim citing its test, code or document line at a recorded commit, and the owner can later learn which pages may no longer say what the product does [1].

## Context
- Who: a product owner, naming the repositories and documents to read, answering each page, and asking at any time after a run from code which pages changed [2] [3] [4]; the product writes [3].
- Depends on: none.
- Read first: bi-38; the capability's rules.
- Out of scope: the last page of the whole model; rewriting the pages whose cited lines changed.

## Expectation
- What the person sees and enters:
  - The map, on one page: each capability in their words, who it is for, its ways in and tests, what was left out and why, and a link to the whole map [5]. They type yes, "leave out" a capability, or what is wrong [2].
  - One page for each capability: what it approves, how many criteria a test proves, the suspected defects, and its open questions with proposed answers [6]. They type yes, or answer a question otherwise [3].
  - Which pages changed, for one product, when they ask: each page named, the source, and why: the lines changed since the commit, or the page records no commit that holds the file [7].
- When it is refused:
  - Map a product that exists > the check still fails after its one round of fixes
  - Write a capability from code > the check still fails after its one round of fixes
  - Answer a page > a capability the map does not hold
  - Answer a page > a question that is not on the page
- What the product keeps: the map, with the commit read of each repository; the owner's words, who and when [8] [9]; each page's sources by kind, with file and line, and the commit of each repository it cites [10]. Naming the pages whose lines changed keeps nothing [7].
- What it sends: nothing.
- Rules:

  **The map**
  - A way in is a screen, route, interface, event, timed job, command, public function or pipeline input; a call between services is evidence, never a capability [9].
  - A capability that spans services is one entry that cites each [9].

  **Each capability**
  - Code and document agree: cite both; only code: one question, features or accidents; only a document: asked for, not built; they disagree: a question proposing today's code; code that looks wrong: a suspected defect, as it behaves; unclear: asked, never guessed [11].
  - All features of one capability stand on one page [12].
  - Each criterion notes the test that proves it, or none; a missing test is never a failure [10].

  **The pages whose cited lines changed**
  - A person's answer, and a document outside every repository, are never compared [7].
  - A page whose cited file is gone, or now ends before the cited line, is not named: suspected defect D1 [7].
- Acceptance criteria:

  **The map**
  - Given a map that holds its shape, when it is checked, then it is drawn in full and counts the tests of each capability [9] (proven by [13])
  - Given an entry whose way in is a call between services, when it is checked, then it is refused [9] (proven by [14])
  - Given a map whose page the page check refuses, when that happens first, then the map goes back to an author once [15] (proven by [16])
  - Must never: a feature page is written before the owner approves the map [15] (proven by [17])
  - Must never: one capability stands as two entries [9] (proven by [18])

  **Each capability**
  - Given a claim with no source, when the check runs, then it fails [10] (proven by [19])
  - Given a rule only a document says, stated as built, when the check runs, then it fails [10] (proven by [20])
  - Given a page that records no commit, when the check runs, then it fails [10] (proven by [21])
  - Must never: a suspected defect is written as fixed [10] (proven by [22])
  - Must never: a new assumption passes the check [25] (not proven by a test)
  - Must never: an author that handed in its work is woken for the next capability [23] (proven by [17])

  **The pages whose cited lines changed**
  - Given no cited line changed, when it runs, then it names no page [7] (proven by [24])
  - Given a change to a file no page cites, when it runs, then it names no page [7] (proven by [24])
  - Given a cited line changed, when it runs, then it names that page, saying the lines changed since its commit [7] (proven by [24])
  - Must never: it names a page whose cited lines are unchanged [7] (proven by [24])
  - Must never: it changes a page [7] (not proven by a test)
- Example: a shop's checkout and its payment job are one capability, placing an order, citing both. Its refund rule stands in a document only, so the README lists it as asked for, not built. Later the payment rule tries once more, and the order page that cites it is named.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:5
- [2] code: garura:core/components/commands/specify-product/SKILL.md:61-82
- [3] code: garura:core/components/commands/specify-product/SKILL.md:68-89
- [4] code: garura:core/components/commands/specify-product/SKILL.md:144-145
- [5] code: garura:core/components/commands/specify-product/scripts/from_code.py:513-551
- [6] code: garura:core/components/commands/specify-product/scripts/from_code.py:619-672
- [7] code: garura:core/components/commands/specify-product/scripts/from_code.py:1177-1192
- [8] code: garura:core/components/commands/specify-product/scripts/from_code.py:1004-1013
- [9] code: garura:core/components/commands/specify-product/scripts/from_code.py:449-510
- [10] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:57-74
- [11] code: garura:core/components/skills/author-product-spec/reference/from-code.md:60-95
- [12] person: statement-2026-12-28.md:11
- [13] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:416-422
- [14] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:430-435
- [15] code: garura:core/components/commands/specify-product/scripts/from_code.py:884-910
- [16] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:773-793
- [17] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:503-528
- [18] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:446-451
- [19] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:256-258
- [20] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:288-292
- [21] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:373-375
- [22] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:348-352
- [23] code: garura:core/components/commands/specify-product/scripts/from_code.py:14-31
- [24] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:381-391
- [25] person: statement-2026-12-30-design.md:18

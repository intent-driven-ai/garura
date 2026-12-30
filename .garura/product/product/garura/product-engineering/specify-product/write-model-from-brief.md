# Feature: Write the model from a brief

Serves: bi-38   ·   Stage: confirmed - 2026-12-30

## Intent
A product owner's brief, or their change of mind, becomes a product model they recognise as what they asked, with no page saying how to build it and no page that still states a rule they replaced [1] [2].

## Context
- Who: a product owner, or someone acting for one, at the keyboard [3].
- Depends on: none.
- Read first: bi-38; the capability's rules; Analyse the change against the code and the model.
- Out of scope: asking the owner when the input is thin; the check, the review and the yes at the end; what the other commands do with the product named.

## Expectation
- What the person sees and enters:
  - The product: its name as the first word or after --product, or none [4]. With no product yet, they are asked its name, with the repository's folder name proposed [5].
  - What they ask: a brief, a document or plain words; typed words are kept word for word [6].
  - A change of mind: the change in their own words, for a model that is there [7].
  - A correction at the last page: what is wrong, or a part to drop and why, in their words [8] [9].
- When it is refused:
  - Specify a product > the check still fails after its one round of fixes
  - Change the model > the check still fails after its one round of fixes
  - Name the product > the name is not a product name
  - Name the product > several products and none named
  - Name the product > the model sits directly in the product place
  - Correct the model > a part is dropped with no reason
- What the product keeps:
  - Each source byte for byte, a new one beside the old ones; intents, domains, capabilities, features, DATA and questions, all proposed [10] [11] [12].
  - The product chosen for the issue, so later runs of the issue need not be told [5] [13].
  - Each replaced part marked superseded, with what replaced it and the two to four words of the old rule; the decision under the README's Decisions [12].
  - A dropped part keeps only its title and one line with the date and the reason; the index marks it dropped [14].
- What it sends: nothing until the last page; after a correction, the corrected last page [8].
- Rules:

  **What is there already**
  - Before a page is written, the model, the code and the tests are searched for what is there already [31] [32].

  **Which product the run writes**
  - The product is the one named, else the one kept for the issue, else the only one there [13].
  - A name is lower-case letters, digits and hyphens [5].

  **What goes on a page**
  - A feature no source asks for goes under "Not asked for, may be needed" in the README [11] [15].
  - An assumption never narrows, widens, time-limits or adds an exception to a stated rule: that is a question [11] [15].

  **A change of mind, or a correction**
  - A decision the owner states is applied, not asked [7] [12].
  - A question is raised only when the decision leaves something unclear, with a proposed answer [12].
  - A correction is the owner's decision, applied to every page it touches [9].
- Acceptance criteria:

  **Which product the run writes**
  - Given a new product named, when the run starts, then its folder is made and the model goes there [5] (proven by [16])
  - Given no product yet and none named, when the run starts, then the owner is asked its name, the folder name proposed [5] (proven by [16])
  - Given a product kept for the issue, when a later run names none, then it is that product [13] (proven by [17])
  - Must never: a run with several products and none named writes into one of them [13] (proven by [17])
  - Must never: a folder is made for a name that is not a product name [5] (not proven by a test)

  **What goes on a page**
  - Given a brief, when the model is written, then it holds intents, features with Intent, Context and Expectation, DATA and an Actions table [15] (proven by [18])
  - Given a citation past the end of its source, when the check runs, then it fails [15] (proven by [19])
  - Given an assumption that time-limits a stated rule, when the check runs, then it warns [15] (proven by [20])
  - Given something that no source says and that changes what gets built, when the model is written, then it is a question to the owner and no page states it [33] [34] (not proven by a test)
  - Given an assumption from before 2026-12-30 that a change reaches, when the model is written, then a source backs it, the owner is asked, or it is gone [34] (not proven by a test)
  - Must never: a new assumption passes the check [33] (not proven by a test)
  - Must never: a page names a technology, a framework, a vendor or a database [15] (proven by [21])
  - Must never: a proposed answer stands with nothing it rests on [15] (proven by [22])

  **A change of mind, or a correction**
  - Given a replaced part, when the check runs, then it must name what replaced it and its page must be a stub of a title and at most five lines [23] (proven by [24])
  - Given the old rule's words still on a live page, when the check runs, then it fails [23] (proven by [25])
  - Given the old rule named under the README's Decisions, when the check runs, then it passes [23] (proven by [26])
  - Must never: a live feature serves only a replaced intent [23] (proven by [27])
  - Must never: a replaced assumption is cited as if it still stands [23] (proven by [28])
  - Given a part to drop with its reason, when it is dropped, then its page holds its title and the date and the reason [14] (proven by [29])
  - Given a correction, when a new author has applied it, then the last page is shown again [8] (not proven by a test)
  - Must never: a part is dropped with no reason [30] (proven by [29])
  - Must never: a new review runs after a correction [8] (not proven by a test)

  **What is there already**
  - Given a requirement that a feature of the model meets in part, when the model is written, then that feature is changed, and only what is missing is added [32] (not proven by a test)
  - Must never: a page is written before what is there already was looked at [31] (not proven by a test)
- Example: a clinic owner types two paragraphs on booking; the cancellation limit cites the brief's line that states it. Later they type "we've decided: no late-cancellation fee"; the fee's feature becomes a stub, and no page still charges it.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:5
- [2] person: statement-2026-12-28-features.md:22
- [3] document: garura:core/components/commands/specify-product/reference/ice.md:23
- [4] code: garura:core/components/commands/specify-product/SKILL.md:34-42
- [5] code: garura:core/components/commands/_shared/run_check.py:388-419
- [6] code: garura:core/components/commands/specify-product/SKILL.md:30-33
- [7] code: garura:core/components/agents/product-manager.md:50
- [8] code: garura:core/components/commands/specify-product/SKILL.md:122-131
- [9] code: garura:core/components/agents/product-manager.md:71-74
- [10] code: garura:core/components/skills/author-product-spec/SKILL.md:59-62
- [11] code: garura:core/components/commands/specify-product/reference/run.yaml:10-14
- [12] code: garura:core/components/skills/author-product-spec/SKILL.md:200-219
- [13] code: garura:core/components/commands/_shared/places.py:172-189
- [14] code: garura:core/components/commands/specify-product/scripts/set_stage.py:97-104
- [15] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:17-55
- [16] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:125-136
- [17] test: garura:core/components/commands/_shared/test_manifest_support.py:670-692
- [18] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:198-202
- [19] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:433-435
- [20] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:475-478
- [21] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:416-423
- [22] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:512-515
- [23] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:24-29
- [24] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:277-295
- [25] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:297-301
- [26] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:311-314
- [27] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:316-321
- [28] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:303-309
- [29] test: garura:core/components/commands/specify-product/scripts/test_set_stage.py:108-114
- [30] code: garura:core/components/commands/specify-product/scripts/set_stage.py:69-70
- [31] person: statement-2026-12-29.md:26
- [32] person: statement-2026-12-29.md:12
- [33] person: statement-2026-12-30-design.md:14
- [34] person: statement-2026-12-30-design.md:18

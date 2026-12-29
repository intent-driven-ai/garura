# Feature: Confirm the model on one page

Serves: bi-38   ·   Stage: confirmed - 2026-12-29

## Intent
A script has checked the model, and so has a reviewer with fresh eyes where the project's review setting asks for one, which light does not, before the owner reads one page with every open question and its proposed answer, and only their explicit yes confirms the model [1]. R94, approved and not built yet: that page shows the analysis of the change [29], and asks only the open questions that belong to it [34].

## Context
- Who: a product owner at the keyboard [2]; the product, on its own, for the check after each pass of the author and for the review the project's setting asks for [3] [4].
- Depends on: A90, A93, Q62.
- Read first: bi-38; the capability's rules; Write the model from a brief, for a correction at this page; Approve the analysis on one page, for what the page holds.
- Out of scope: the page of each capability written from code, which Write the model of an existing product from its code covers.

## Expectation
- What the person sees and enters:
  - Nothing while the check passes; when it still fails after its round, what fails [5]. Nothing of the review; its findings go to a new author [4].
  - R94, approved and not built yet: one page, whole [6], that shows the analysis of the change, as Approve the analysis on one page says [29]. They type yes, or answer a question otherwise.
  - R94: Today the page holds instead: what they approve, in the words of the README's summary, naming every part their yes confirms [7], what changed, the assumptions that matter most, each open question with its proposed answer and what it rests on, and links to the full files [2] [8]. They type yes, or answer a question otherwise.
- When it is refused:
  - Specify a product > the check still fails after its one round of fixes
  - Confirm the model > the reply decides nothing
- What the product keeps: the check's answer and the reviewer's findings, in the run's folder [9] [10]; the owner's words, who and when; each part they confirmed, with the date; each question with a proposed answer settled as one line [2] [11].
- What it sends: every problem the check finds, at once, to one new author [3] [5]; the model, its sources and the review questions to the reviewer [4] [12].
- Rules:

  **The check**
  - The label of the criteria is exactly "Acceptance criteria:" on its own line [9].
  - No page, assumption or question has a limit of words [13]; an assumption stands on one line with its basis [9].

  **The review with fresh eyes**
  - No round at off, one at risky and once, two at twice [4].
  - It also lists what is said twice, and each sentence nobody understands at first reading [12] [14].
  - From code, the reviewer also gets each cited line as it read at the commit its page records [4] [15].

  **The yes**
  - A question with no proposed answer stays open after the yes [11].
  - R94: Today the page asks every open question of the model, and a yes settles each one that has a proposed answer [8] [11].
  - R94, approved and not built yet: The page asks only the open questions that belong to this change, and a yes settles only those [34] (A93).
  - After the yes only the check runs: no author and no second review [11].

  **The page that shows the analysis**
  - R94, approved and not built yet: What the page holds, and what the yes confirms and leaves proposed, is as Approve the analysis on one page says [30].
  - R94, approved and not built yet: The last page of a model written from code takes neither the README's summary nor the list of assumptions [31]; what stands there is Q62.
  - R94, approved and not built yet: The features are confirmed by name after this page, and their pages show each assumption a feature rests on in full [33].
- Acceptance criteria:

  **The check**
  - Given a longer label for the criteria, when the check runs, then it fails, naming the page and the label [9] (proven by [16])
  - Given a long page, assumption or open question, when the check runs, then it neither fails nor warns about the length [13] (proven by [17])
  - Given a refusal worded differently on a page, when the check runs, then it fails, and a copy warns [9] (proven by [18])
  - Given the check still failing after one round of fixes, when the author ends, then the run stops and shows what fails [5] (proven by [19])
  - Must never: a second round of fixes in one pass [5] (proven by [19])
  - Must never: a capability page with no Actions table passes [9] (proven by [20])

  **The review with fresh eyes**
  - Given a run at the light depth, when the model passes its check, then no review runs [4] (proven by [21])
  - Given a model from code, when the review starts, then the cited lines are quoted as they read at each page's commit [15] (proven by [22])
  - Given findings, when the review ends, then a new author puts them right [4] (not proven by a test)
  - Must never: the reviewer receives what the author handed in, or its reasoning [4] [23] (proven by [24])
  - Must never: the reviewer receives another reviewer's findings [23] (not proven by a test)

  **The yes**
  - Given a plain yes, when it is recorded, then every part that the page says the yes confirms is confirmed, each proposed answer that the page asked about settled, and the check runs [11] (proven by [25])
  - Given open questions, when the last page is made, then it holds every one [8] (proven by [26])
  - Given the last page turned off, when the run ends, then nothing is confirmed and the reply says the stop was skipped [2] (proven by [27])
  - Must never: a part is confirmed without the owner's explicit yes [2] [11] (proven by [27])
  - Must never: a part that is not proposed, or not in the index, is changed [11] (proven by [28])

  **The page that shows the analysis**
  - R94, approved and not built yet: Given a change of the model, when the last page is made, then it shows the analysis of that change [29] (not proven by a test)
  - R94, approved and not built yet: Given an open question of an earlier change, when the page is made and the owner says yes, then the page did not ask it and it stays open [34] (not proven by a test)
  - R94, approved and not built yet: Given a feature that rests on two assumptions, when its page is shown, then both stand there in full [33] (not proven by a test)
  - R94, approved and not built yet: Given a model written from code, when its last page is made, then neither the README's summary nor the list of assumptions stands on it [31] (not proven by a test)
  - R94, approved and not built yet: Given the last page turned off, when the pages of the model are written, then the analysis is still shown, and nothing is confirmed [32] (A90) (not proven by a test)
- Example: a refusal worded on a feature page is named by the check, and a new author names the row instead; the reviewer finds a fee the brief never mentions, which moves to "Not asked for, may be needed"; the owner then types yes and answers one question otherwise, and that question is settled as they said.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:5
- [2] code: garura:core/components/commands/specify-product/SKILL.md:113-131
- [3] code: garura:core/components/commands/specify-product/SKILL.md:93-98
- [4] code: garura:core/components/commands/specify-product/SKILL.md:100-109
- [5] code: garura:core/components/commands/_shared/handoff.py:1430-1447
- [6] person: statement-2026-12-28.md:2
- [7] person: statement-2026-12-28.md:11
- [8] code: garura:core/components/commands/_shared/handoff.py:1156-1182
- [9] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:1-55
- [10] code: garura:core/components/commands/specify-product/reference/run.yaml:61-76
- [11] code: garura:core/components/commands/specify-product/scripts/set_stage.py:1-31
- [12] code: garura:core/components/commands/specify-product/reference/review-questions.md:1-10
- [13] person: statement-2026-12-28.md:4
- [14] person: statement-2026-12-28.md:5
- [15] code: garura:core/components/commands/specify-product/scripts/from_code.py:1151-1174
- [16] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:355-367
- [17] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:563-572
- [18] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:547-552
- [19] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:168-177
- [20] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:410-412
- [21] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:255-262
- [22] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:890-904
- [23] code: garura:core/components/agents/fresh-eyes-reviewer.md:32-36
- [24] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:225-233
- [25] test: garura:core/components/commands/specify-product/scripts/test_set_stage.py:58-81
- [26] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:178-196
- [27] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:214-222
- [28] test: garura:core/components/commands/specify-product/scripts/test_set_stage.py:97-101
- [29] person: statement-2026-12-29.md:26
- [30] person: statement-2026-12-29.md:15-18
- [31] person: statement-2026-12-29.md:21
- [32] person: statement-2026-12-29.md:20
- [33] person: statement-2026-12-29.md:20
- [34] person: statement-2026-12-29-corrections.md:10

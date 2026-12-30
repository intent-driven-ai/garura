# Feature: Approve the analysis on one page

Recommended: R94, from the person

Serves: bi-38   ·   Stage: confirmed - 2026-12-30

## Intent
Before anything is built, the person reads the whole analysis on one page, and their yes holds for exactly what they read [1] [2] [3].

## Context
- Who: a product owner at the last page of /specify-product [4]; a developer or a tester in /fix-work [5].
- Depends on: A85, A90, A92, A93, A95, A102.
- Read first: bi-38; the capability's rules; Confirm the model on one page; Fix the defect with a test that fails first.
- Out of scope: writing the analysis; the pages of a model written from code, which are the map, the page of each capability and the pages where its features are confirmed by name [6] [37]; the approval of screens, a technical design or a plan; a lowered quality bar that is put back alone, which has a short page of its own [18].

## Expectation
- What the person sees and enters:
  - For a change of the model (a new requirement, an enhancement or a change of mind): what is asked, why it is needed, what was done before, what the yes confirms, what changes in the model, in one tree and below it, the open questions of this change, and the links [13] [22] [23]. What the yes confirms names each business intent, each capability and each feature of the change [38].
  - For a fix: the opening of the analysis, word for word [12]. Then its parts, whole and in order. Beside them only what the yes confirms, what changed since last time, the open questions of this change, and the links [1] [13]. What the yes confirms names the criterion that the defect breaks, when the analysis names one [24].
  - They type yes, answer a question otherwise, or say what is wrong. With a change of the model they can also refuse a feature by name, with the reason [39].
- When it is refused:
  - Approve the analysis > the reply decides nothing
  - Approve the analysis > a feature is refused with no reason
  - Approve the analysis > changed since the yes
- What the product keeps: the page as shown; who approved, when, and their words; the parts of the model the yes confirmed, with the date; when the page of a change of the model is shown again, the person's words and the changed lines as they last saw them [32].
- What it sends: nothing.
- Rules:

  **What stands on the page**
  - The page is made from the analysis and, for a change of the model, from a comparison of the model before and after the run, which a script makes [1] [25]. From the README's summary and the list of assumptions it takes only the lines that changed [8] [26].
  - It names every page of the model this run changed, and no other as changed [1].
  - For a fix, it shows each new test, and each test that is rewritten and why [9] [10].
  - For a fix, it shows every assumption the change rests on, in full [7]. For a change of the model, nothing on it is a guess [22]. Q70 is about the assumptions that a changed feature rests on.
  - For a risky fix, it says what the fresh reviewers found, or that nobody looked (A85).
  - Nothing is left out because it is long [14]. For a change of the model, a long line that changed is cut to the words that changed, in the tree and below it [26].
  - It asks only the open questions of this change [13] (A93).

  **Why a change of the model is needed**
  - The part "Why is this needed" gives the reason, names its source and quotes the words of that source [27] [28].
  - When no source gives a reason, the part says: "Nothing says why this is needed." [29]
  - The page has no part "What changed since last time" [28].

  **The tree of what changes in the model**
  - The changes stand as the model is built: the business intent, under it the capability, under that the feature, each with its id and its title [30].
  - Every changed line of an intent, a capability or a feature stands under that part, as it was and as it is now, and none is only counted [26] [30]. A part that did not change is there only to show the place [30].
  - A feature that serves several intents stands once, under its first intent, with "also serves" and the other intents beside it [31]. Q68 is about a capability that serves several intents.
  - Every other changed line of the model belongs to no branch of the tree and stands below it, with the same was and now [26] [31] [36]. That is a line of what the product keeps, of a domain page, of the rules for the whole product or of anything else in the README, such as its decisions and what is asked for and not built. It is also a recommendation or an assumption that changed or went away.
  - An open question of this change stands with the open questions, not below the tree [13].

  **When the page of a change of the model is shown again**
  - The person's words stand once, above the tree [32].
  - Each line that changed since they last saw the page is marked "after your correction". A change that was undone is marked "taken back" [32].

  **When it is shown**
  - /specify-product shows it once, after the model is written and before any code [4]. No page that asks only about the features comes after it [40].
  - A project can turn off the wait of /specify-product: the analysis is still shown, and nothing is confirmed (A90) [4].
  - /fix-work shows it for every fix and waits for the yes. No setting turns that off [19].
  - Findings fixed together get one page and one yes [15].

  **What the yes holds for**
  - The yes to a change of the model confirms every part that the change touched and the page shows, and no other: its business intents, its capabilities and its features [11] [40]. A part that the page does not show, such as one an earlier run left proposed, stays proposed, and the page names it [11] [41].
  - A yes settles only the questions the page asked [13].
  - When any word of the analysis changes, or any line of the model that the run changed, the person is asked again [3] [19] [33]. So a new analysis is always shown again [19]. Another layout of the page is no change [33].
  - An unchanged yes holds in a later run on the same computer [20].
  - When the analysis of several findings changes, what is committed stays, and nothing more is fixed before the new yes (A95).
  - In the same reply as the yes, the person can refuse a feature by name, with the reason. The yes holds for the rest of the page, and nobody is asked again because of the refusal [39] [40].
  - A refused feature that this change added is dropped, and its page keeps why [34]. Q69 is about a feature that was there before the change.
  - In the same reply as the yes, the person can also answer a question about a feature [39]. When the answer changes a line of the model, that yes no longer counts: the page comes again, and no part of the change is confirmed before the yes to it [3]. Q71 is about the parts that the answer did not reach.

  **When the person says otherwise**
  - The analysis is put right from their words and shown again, as often as needed (A92). In /specify-product this is Correct the model.
  - When a person overrides what Garura found or advised, the record says who did and why [21] (A102).
- Acceptance criteria:

  **What stands on the page**
  - Given an analysis, when the page is made, then every part it holds stands there, whole [1] (not proven by a test)
  - Must never: a sentence of the README that did not change, or an assumption that did not change and that this change does not rest on, stands on the page [1] [8] (not proven by a test)
  - Must never: anything is cut because it is long, save a long line of the model that changed, which keeps the words that changed [14] [26] (not proven by a test)

  **Why a change of the model is needed**
  - Given a reason that stands in the issue, when the page is made, then it gives the reason, names the issue and quotes its words [27] (not proven by a test)
  - Given a change that no source gives a reason for, when the page is made, then it says "Nothing says why this is needed." [29] (not proven by a test)
  - Must never: the page gives a reason in words that the source it names does not hold [27] (not proven by a test)

  **The tree of what changes in the model**
  - Given one changed line in a feature, when the page is made, then its intent, its capability and the feature stand there with id and title, and only the feature has a line as it was and as it is now [30] (not proven by a test)
  - Given a changed feature that serves two intents, when the page is made, then the feature stands once, under the first, with "also serves" and the second beside it [31] (not proven by a test)
  - Given a changed rule for the whole product, when the page is made, then the rule stands below the tree, as it was and as it is now [31] (not proven by a test)
  - Given a change that takes out an assumption, when the page is made, then the assumption stands below the tree as it was, and the page says that it is gone [26] [36] (not proven by a test)
  - Must never: a changed line of the model is left out, or only counted [25] [26] (not proven by a test)

  **When the page of a change of the model is shown again**
  - Given a correction that changed two lines, when the page is shown again, then the person's words stand once above the tree, and both lines are marked "after your correction" [32] (not proven by a test)
  - Given a change that a correction undid, when the page is shown again, then it is marked "taken back" [32] (not proven by a test)

  **When it is shown**
  - Given a fix with nothing risky in it, when its analysis is there, then nothing is tested or fixed before the yes [19] (not proven by a test)
  - Given settings that say the fix's wait is off, when a fix runs, then it waits all the same [19] (not proven by a test)
  - Given five findings fixed together, when their analysis is there, then the person reads one page and is asked for one yes [15] (not proven by a test)
  - Given a change of the model, when its pages are written, then the analysis is shown once, and no page that asks only about its features comes after the yes [4] [40] (not proven by a test)
  - Must never: code is written for a change of the model whose analysis was never shown [2] [4] (not proven by a test)

  **What the yes holds for**
  - Given a page that shows a changed intent, capability and feature, when the person says yes, then all three are confirmed [40] (not proven by a test)
  - Given a yes that refuses, with a reason, one feature that the change added, when it is recorded, then that feature is dropped, its page keeps the reason, and every other part of the change is confirmed [34] [39] [40] (not proven by a test)
  - Given a yes with an answer that changes a line of a feature, when the answer is applied, then the page comes again, and no part of the change is confirmed before the yes to it [3] [39] (Q71) (not proven by a test)
  - Given a feature an earlier run left proposed, when the person says yes to another change, then it stays proposed and the page named it [11] (not proven by a test)
  - Given a yes and an unchanged analysis, when a later run starts on the same computer, then nobody is asked again [20] (not proven by a test)
  - Given an open question the page did not ask, when the person says yes, then it stays open [13] (not proven by a test)
  - Must never: a yes confirms a part that this change did not touch, or that the page does not show [11] [41] (not proven by a test)
  - Must never: work goes on under a yes to an analysis that has changed [3] (not proven by a test)

  **When the person says otherwise**
  - Given a fix, when the person says its cause is wrong, then the analysis is put right and shown again before anything is fixed [19] (A92) (not proven by a test)
  - Must never: an override is kept without who and why [21] (not proven by a test)
- Example: a tester reports that a discount code entered twice comes off twice. The page opens: "You approve that a discount code counts once in a basket." It says that the total adds each listed code, and that this came in on 3 June, with the issue on using two codes in one basket. The total will count each code once. A new test enters SAVE5 twice; one test that expects two discounts is rewritten. The tester types yes. Then the analysis gains a second file; the page says what is different and asks again. In another run, a clinic's owner asks that a patient may move a visit. The page quotes their message for the reason, "the phone rings all morning". Its tree has the intent on visits and the capability, both unchanged, and under them the feature, with one line as it was and as it is now. The owner types "not on the day itself". The page comes again with these words above the tree, and that line is marked "after your correction". This time the owner types yes. The feature is confirmed with that one yes, and no other page asks about it.

## Sources
- Checked against: garura df89daaad418965593575b0ca7e90f65cfead100
- [1] person: statement-2026-12-29.md:15
- [2] person: statement-2026-12-29.md:14
- [3] person: statement-2026-12-29.md:18
- [4] person: statement-2026-12-29.md:20
- [5] person: statement-2026-12-29.md:19
- [6] person: statement-2026-12-29.md:21
- [7] person: statement-2026-12-29.md:16
- [8] person: statement-2026-12-29.md:5
- [9] person: statement-2026-12-29.md:22
- [10] person: statement-2026-12-29.md:23
- [11] person: statement-2026-12-29.md:17
- [12] person: statement-2026-12-29-corrections.md:9
- [13] person: statement-2026-12-29-corrections.md:10
- [14] person: statement-2026-12-29-corrections.md:8
- [15] person: statement-2026-12-29-corrections.md:7
- [18] person: statement-2026-12-30.md:16
- [19] person: statement-2026-12-30.md:14
- [20] person: statement-2026-12-30.md:17
- [21] person: statement-2026-12-30.md:8
- [22] person: statement-2026-12-30-design.md:9
- [23] document: garura:docs/adr/086-the-product-manager-hands-over-a-short-page-of-what-changes-in-the-product-model.md:27
- [24] code: garura:core/components/commands/_shared/analysis.py:714-715
- [25] person: statement-2026-12-30-design.md:13
- [26] person: statement-2026-12-30-design.md:19
- [27] person: statement-2026-12-30-design.md:12
- [28] person: issue-1282.md:22
- [29] person: statement-2026-12-30-design.md:10
- [30] person: issue-1282.md:23-33
- [31] person: statement-2026-12-30-design.md:21
- [32] person: statement-2026-12-30-design.md:20
- [33] code: garura:core/components/commands/_shared/analysis.py:531-535
- [34] code: garura:core/components/commands/specify-product/scripts/set_stage.py:26
- [36] person: issue-1282.md:42
- [37] person: issue-1283.md:17
- [38] person: issue-1283.md:13
- [39] person: issue-1283.md:15
- [40] person: statement-2026-12-30-one-yes.md:7-9
- [41] person: issue-1283.md:16

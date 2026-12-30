# Feature: Approve the analysis on one page

Recommended: R94, from the person

Serves: bi-38   ·   Stage: confirmed - 2026-12-29

## Intent
Before anything is built, the person reads the whole analysis on one page, and their yes holds for exactly what they read [1] [2] [3].

## Context
- Who: a product owner at the last page of /specify-product [4]; a developer or a tester in /fix-work [5].
- Depends on: A85, A86, A88, A89, A90, A92, A93, A95, A102.
- Read first: bi-38; the capability's rules; Confirm the model on one page; Fix the defect with a test that fails first.
- Out of scope: writing the analysis; the page of each capability's features, where each feature is confirmed by name [4]; the pages of the map and of each capability of a model written from code [6]; the approval of screens, a technical design or a plan; a lowered quality bar that is put back alone, which has a short page of its own [18].

## Expectation
- What the person sees and enters:
  - The opening of the analysis, word for word [12]. Then its parts, whole and in order. Beside them only what the yes confirms, what changed since last time, the open questions of this change, and the links [1] [13].
  - Under what the yes confirms: each new or changed rule and criterion of the model, in the model's own words [7]. For a fix, the criterion it breaks, when the analysis names one (A88).
  - They type yes, answer a question otherwise, or say what is wrong.
- When it is refused:
  - Show the analysis > a changed page left out
  - Show the analysis > a page this run did not change
  - Show the analysis > a rule the model does not hold
  - Approve the analysis > the reply decides nothing
  - Approve the analysis > changed since the yes
- What the product keeps: the page as shown; who approved, when, and their words; the parts of the model the yes confirmed, with the date.
- What it sends: nothing.
- Rules:

  **What stands on the page**
  - The page is made from the analysis alone, never from the README or the list of assumptions [1] [8].
  - It names every page of the model this run changed, and no other as changed [1].
  - It shows each new test, and each test that is rewritten and why [9] [10].
  - It shows every assumption the change rests on, in full [7].
  - For a risky fix, it says what the fresh reviewers found, or that nobody looked (A85).
  - Nothing is cut because it is long [14].
  - It asks only the open questions of this change [13] (A93).

  **When it is shown**
  - /specify-product shows it once, after the model is written and before any code. The features are then confirmed by name [4].
  - A project can turn off the wait of /specify-product: the analysis is still shown, and nothing is confirmed (A90) [4].
  - /fix-work shows it for every fix and waits for the yes. No setting turns that off [19].
  - Findings fixed together get one page and one yes [15].

  **What the yes holds for**
  - A yes confirms only what this change touched. A part an earlier run left proposed stays proposed, and the page names it [11].
  - A yes settles only the questions the page asked [13].
  - When any word of the analysis changes, the person is asked again [3] [19] (A89). So a new analysis is always shown again [19].
  - An unchanged yes holds in a later run on the same computer [20].
  - When the analysis of several findings changes, what is committed stays, and nothing more is fixed before the new yes (A95).
  - A feature the owner refuses by name stays proposed; the rest of the yes holds (A89).

  **When the person says otherwise**
  - The analysis is put right from their words and shown again, as often as needed (A92). In /specify-product this is Correct the model.
  - When a person overrides what Garura found or advised, the record says who did and why [21] (A102).
- Acceptance criteria:

  **What stands on the page**
  - Given an analysis, when the page is made, then every part it holds stands there, whole [1] (not proven by a test)
  - Given a changed page of the model that the page to approve does not name, when it is checked, then it is refused [1] (not proven by a test)
  - Given a rule in other words than the model's, when the page is checked, then it is refused [1] [7] (not proven by a test)
  - Must never: a sentence of the README, or an assumption this change does not rest on, stands on the page [1] [8] (not proven by a test)
  - Must never: a part is cut because it is long [14] (not proven by a test)

  **When it is shown**
  - Given a fix with nothing risky in it, when its analysis is there, then nothing is tested or fixed before the yes [19] (not proven by a test)
  - Given settings that say the fix's wait is off, when a fix runs, then it waits all the same [19] (not proven by a test)
  - Given five findings fixed together, when their analysis is there, then the person reads one page and is asked for one yes [15] (not proven by a test)
  - Given a new requirement, when the model is written, then the analysis is shown once, and the features are asked after it [4] (not proven by a test)
  - Must never: code is written for a new requirement whose analysis was never shown [2] [4] (not proven by a test)

  **What the yes holds for**
  - Given a feature an earlier run left proposed, when the person says yes to another change, then it stays proposed and the page named it [11] (not proven by a test)
  - Given a yes and an unchanged analysis, when a later run starts on the same computer, then nobody is asked again [20] (not proven by a test)
  - Given an open question the page did not ask, when the person says yes, then it stays open [13] (not proven by a test)
  - Must never: a yes confirms a part this change did not touch [11] (not proven by a test)
  - Must never: work goes on under a yes to an analysis that has changed [3] (not proven by a test)

  **When the person says otherwise**
  - Given a fix, when the person says its cause is wrong, then the analysis is put right and shown again before anything is fixed [19] (A92) (not proven by a test)
  - Must never: an override is kept without who and why [21] (not proven by a test)
- Example: a tester reports that a discount code entered twice comes off twice. The page opens: "You approve that a discount code counts once in a basket." It says that the total adds each listed code, and that this came in on 3 June, with the issue on using two codes in one basket. The total will count each code once. A new test enters SAVE5 twice; one test that expects two discounts is rewritten. The tester types yes. Then the analysis gains a second file; the page says what is different and asks again.

## Sources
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

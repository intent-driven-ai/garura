# Feature: Approve the analysis on one page

Recommended: R94, from the person

Serves: bi-38   ·   Stage: confirmed - 2026-12-29

## Intent
Before anything is built, the person reads the whole analysis of the change on one page made from that analysis alone, and their yes holds for exactly what they read [1] [2] [3].

## Context
- Who: a product owner at the last page of /specify-product [4]; a developer or a tester at the page of /fix-work [5].
- Depends on: A85, A86, A88, A89, A90, A92, A93, A95, Q58, Q59, Q60, Q61, Q62, Q63, Q65.
- Read first: bi-38; the capability's rules; Confirm the model on one page; Fix the defect with a test that fails first.
- Out of scope: writing the analysis; the page of each capability's features, on which each feature is confirmed by name [4]; the pages of the map and of each capability of a model written from code [6]; the approval of screens, a technical design or a plan.

## Expectation
- What the person sees and enters:
  - One page that opens with the analysis's own two or three sentences on what they approve, as they stand there [12]. The seven parts follow, whole and in their order. Beside them stand only what the yes confirms, what changed since last time, the open questions that belong to this change, and the links [1] [13].
  - Under what the yes confirms stand the rules of the change as the model holds them, and each new or changed feature with its criteria [7]. For a fix that changes no feature, that is the rule and the criterion the defect breaks (A88).
  - The seventh part, Assumptions, holds every assumption the change rests on, in full; one that the model's list holds stands there with its number (A88) [7].
  - They type yes, answer a question otherwise, or say what is wrong.
- When it is refused:
  - Show the analysis > a changed page left out
  - Show the analysis > a page this run did not change
  - Show the analysis > a rule the model does not hold
  - Approve the analysis > the reply decides nothing
  - Approve the analysis > changed since the yes
- What the product keeps: the page as it was shown; the person's words, who and when; the parts of the model that the yes confirmed, with the date.
- What it sends: nothing.
- Rules:

  **What stands on the page**
  - The page is made from the analysis alone: it takes nothing from the README and does not pick from the list of assumptions [1] [8].
  - Under what the yes confirms it names every page of the model that this run changed, and no other [1]. The parts that an earlier run left proposed stand apart from these, as not confirmed by this yes; naming them there is not refused [11].
  - The person reads which tests will be written, and which tests that are there will be rewritten and why [9] [10].
  - The person reads how the product came to be as it is there: for a fix, which commit brought the defect in, when, for which issue and why nobody noticed [16] [17].
  - For a risky fix, what the fresh reviewers found, or that nobody looked, stands under Context (A85).
  - No part of the analysis is cut or shortened on the page, however long it is [14].
  - A question belongs to this change when this run wrote it or changed it, or when a page that this run changed names it among what it depends on (A93). Every other open question stays off the page.

  **When it is shown**
  - /specify-product shows it once, after the pages of the model are written and before any code; the features are then confirmed by name [4].
  - /fix-work shows it for every fix and waits for the yes, by default [5]. For several findings of a review fixed together it shows one page, once, and waits for one yes [15].
  - In a project whose settings turn that stop off, /fix-work shows the analysis and goes on without waiting [5]; for a risky fix, see Q59.
  - In a project whose settings turn off the last page's stop of /specify-product, the analysis is still shown once; nobody is waited for, and nothing is confirmed (A90) [4].

  **What the yes holds for**
  - A yes confirms only what this change touched. A part that an earlier run left proposed stays proposed, and the page names it [11].
  - A yes settles only the open questions that the page asks; every other question stays open [13].
  - When the analysis changes after the yes, the yes no longer counts and the person is asked again [3]. A change is any other word in its opening, in the seven parts, or in a rule or criterion that the yes confirms; the same analysis laid out in another way is none (A89).
  - When the one analysis of several findings changes, what is already committed stays, and nothing more is fixed before the new yes (A95).
  - While nothing changed, the yes holds in a later run too (Q63).
  - A feature that the owner refuses by name afterwards stays proposed, and the yes to the analysis holds for the rest. When they correct it instead, and the correction changes the analysis, they are asked again (A89).

  **When the person says what is wrong**
  - In /specify-product this is Correct the model. In /fix-work the defect analyst puts the analysis right from the person's words, and the page comes back and says what changed, as often as they say that something is wrong; nothing is fixed before their yes (A92).
- Acceptance criteria:

  **What stands on the page**
  - Given an analysis, when the page is made, then all seven parts stand on it, whole [16] [1] (not proven by a test)
  - Given a page of the model that this run changed, when the page to approve does not name it, then that page is refused [1] (not proven by a test)
  - Given a rule quoted in other words than the model's, when the page is checked, then it is refused [1] [7] (not proven by a test)
  - Given a change that rests on five assumptions, when the page is made, then all five stand on it in full [7] (not proven by a test)
  - Must never: a sentence of the README's summary stands on the page [1] [8] (not proven by a test)
  - Must never: an assumption that this change does not rest on is picked onto the page [1] [8] (not proven by a test)
  - Given an analysis, when the page is made, then it opens with the analysis's own sentences on what the person approves, word for word [12] (not proven by a test)
  - Given an open question that does not belong to this change, when the page is made, then the page does not ask it [13] (not proven by a test)
  - Must never: a part of the analysis is cut or shortened on the page because it is long [14] (not proven by a test)

  **When it is shown**
  - Given five findings of a review fixed together, when their analysis is there, then the person reads one page and is asked for one yes [15] (not proven by a test)
  - Given default settings and a fix with nothing risky in it, when its analysis is there, then the person reads it and nothing is fixed before their yes [5] (not proven by a test)
  - Given settings that turn the fix's stop off and a fix with nothing risky in it, when its analysis is there, then it is shown and the fix goes on [5] (not proven by a test)
  - Given a new requirement, when the pages of the model are written, then the analysis is shown once, and the features are asked by name after it [4] (not proven by a test)
  - Must never: code is written for a new requirement whose analysis was never shown [2] [4] (not proven by a test)

  **What the yes holds for**
  - Given a feature an earlier run left proposed, when the person says yes to another change, then that feature stays proposed and the page named it [11] (not proven by a test)
  - Given a yes and an analysis that changed after it, when the run goes on, then the person is asked again and reads what changed [3] (not proven by a test)
  - Given an open question that the page did not ask, when the person says yes, then that question stays open [13] (not proven by a test)
  - Must never: a yes confirms a part that this change did not touch [11] (not proven by a test)
  - Must never: work goes on under a yes to an analysis that has changed [3] (not proven by a test)

  **When the person says what is wrong**
  - Given a fix, when the person says that its cause is wrong, then the analysis is put right and shown again, and nothing is fixed before their yes [5] (A92) (not proven by a test)
- Example: a tester reports that a discount code entered twice comes off twice. The page opens: "You approve that a discount code counts once in a basket, however often it is entered." It says that the total adds each listed code, that it should count each once, and that a new test enters SAVE5 twice and expects it to come off once. It names the commit of 3 June that brought this in, for the issue on using two different codes in one basket; nobody noticed, because no test entered the same code twice, and two different codes must keep working. It says that one test expecting two discounts is rewritten, because it holds the wrong result, and that the other tests of the basket are only run. The tester types yes. Then the analysis gains a second file to fix; the page comes back, says when they said yes and what is different, and asks again.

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
- [16] person: statement-2026-12-29-where-it-came-from.md:6
- [17] person: statement-2026-12-29-where-it-came-from.md:7

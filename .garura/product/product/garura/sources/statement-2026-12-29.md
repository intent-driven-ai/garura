# One analysis before anything is built, 2026-12-29 (#1249, with #1262)

The product owner's words, 2026-12-28: "the analysis isn't on our ways of working. this is how analysis should be done and reported". "what I want to be very clear is the tests you will write for this".
The product owner's words, 2026-12-29: "We need a capability for analysis of current code. In case of a fix, it should use that skill to identify the current implementation, and the gap. In case of specify-product, it should identify what additional work needs to be added."
The product owner's words, 2026-12-29: "Approval should take the analysis from the underlying skill, and its job should be to show and take approval. It should not pick things from readme or assumptions."
The product owner said to the design below, on 2026-12-29: "yes approved. proceed to build".

[What follows is the design they approved, in the session's words.]

1. An analysis has six parts, always all six, in this order, and each may be one sentence: Expectations (the tests that will show that the change has landed, in plain words); Context (every source that was needed, and what each gave, and what the product does today); Changes to the intent (is an intent changed, or is something repaired under one that stays; which one, in its own words, and what it says afterwards); The approach (it opens with the gap between today and what should be); The blast radius (what else the change reaches, and for the tests that are there already, which are rewritten and why, and which are only run); Assumptions (everything taken for granted, each marked as suggested by a source or made up by the one who analysed).
2. New tests stand in Expectations. Tests that are there already stand in The blast radius. Open questions for the person stand after the six parts.
3. For a fix the analysis says how the thing works today, how it should work, and the gap. For a new requirement it says what is there already, and what has to be added or changed, in the model, in the code and in the tests.
4. A new capability, "Analyse a change before it is built", under the business intent bi-38, in the domain Product engineering. It has two features: "Analyse the change against the code and the model", and "Approve the analysis on one page".
5. bi-38 keeps its outcome and gains one proof: before anything is built, the owner has read one analysis of the change, and the page they approved holds all of it. bi-43 stays word for word.
6. The page a person approves is made from the analysis alone. It holds all six parts and nothing else, apart from what the yes confirms, what changed since last time, the open questions and the links. It takes nothing from the README, and it does not pick from the list of assumptions. It is refused when it leaves out a page of the model that this run changed, names one that this run did not change, or quotes a rule the model does not hold.
7. The page shows the rules of the change as the model holds them, each new or changed feature with its criteria, and every assumption the change rests on in full.
8. A yes confirms only what this change touched. A part an earlier run left proposed stays proposed, and the page names it.
9. When the analysis changes after the yes, the yes no longer counts, and the person is asked again.
10. /fix-work shows the analysis and waits for the person's yes on every fix, by default; today it waits only for a risky one. A project whose settings say off keeps that: the analysis is shown and the fix goes on without waiting.
11. /specify-product shows the analysis once, after the pages of the model are written and before any code. The features are still confirmed by name after that page. Their pages show each assumption a feature rests on in full.
12. A model written from the code of a product that exists keeps its own pages, the map and one page for each capability. Only its last page stops taking the README's summary and the list of assumptions.
13. The person sees the tests that will be written; the builder does not. The test writer sees neither the cause nor the files to be fixed. Both get their part from the one analysis.
14. An existing test is never rewritten without the person having read that it will be; a fix that does so is refused.
15. An approach that rests on something with no source behind it, and does not say so under Assumptions, is refused.
16. R16 is built with this: the analysis of a fix names each test the project already has for the behaviour, whether it passes, and why it passes while the defect is there. R17 is not part of this.
17. The feature "Confirm the model on one page" says that its page shows the analysis of the change. The feature "Find the root cause of a defect" says that its result is the six parts. The feature "Write the model from a brief" says that what is there already is looked at first.
18. A command that starts work on an issue (#1233) will use the same analysis later. It is not part of this.

These behaviours are decided and not built yet when this is written. They are built on the same branch, right after the model is confirmed.

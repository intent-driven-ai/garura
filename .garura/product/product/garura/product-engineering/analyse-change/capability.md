# Capability: Analyse a change before it is built

Serves: bi-38

Before anything is built, one analysis says what the product does today, how it came to be so, what should change and how that will be shown, and the owner reads and approves it on one page [1] [2] [3]. Approved, not built yet (R93, R94) [4].

**For:** a product owner with a new requirement, a developer or a tester with a defect [1].
**In:** the analysis of a new requirement in /specify-product and of a defect in /fix-work, and the page on which a person approves it [1] [5] [6].
**Out:** the yes to each feature by name, which /specify-product still asks for after this page [6]; the page of the map and of each capability of a model written from code [7]; a command that starts work on an issue, which will use the same analysis later [8]; giving the agents of /build-work their part of an analysis, which is an issue of its own [14].
**Never:** fills the page from the README, or picks from the list of assumptions [2] [9]; shows the builder the tests that will be written [10].

## Rules

- An analysis opens by saying, in two or three sentences, what the person approves [15]. Its seven parts follow.
- An analysis has seven parts, always all seven and in this order [18] [11]. No part has a limit of size: each holds what the person needs, and one sentence is only the least it may have [16]:
  1. Expectations: the tests that will show that the change has landed, in plain words.
  2. Context: every source that was needed and what each gave, and what the product does today.
  3. Where it came from: the earlier commits and issues that made the product as it is at this place, and what they decided; for a fix, the commit that brought the defect in [19] [20].
  4. Changes to the intent: whether an intent is changed, or something is repaired under one that stays; which intent, in its own words, and what it says afterwards.
  5. The approach: it opens with the gap between today and what should be.
  6. The blast radius: what else the change reaches; and of the tests that are there already, which are rewritten and why, and which are only run.
  7. Assumptions: everything taken for granted, each marked as suggested by a source or made up by the one who analysed.
- New tests stand in Expectations, tests that are there already in The blast radius, and open questions for the person after the seven parts [12].
- When several findings of a review are fixed together, one analysis covers them all, with one page and one yes [17].
- One analysis serves everyone: the person reads all of it, and in a fix the test writer and the builder each get only their part of it [10] [14].

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Analyse a change | the product | the requirement or the defect, the model, the code, the tests, and the commits and issues that were read | an analysis of a change | a part is missing: "The analysis has no part <name>; all seven are needed, each with one sentence or more"; no opening: "The analysis does not open by saying what the person approves"; an approach with no source: "The approach rests on <what>, which has no source, and Assumptions does not say so"; no gap: "The analysis does not say <how it works today, how it should work, or the gap>"; a commit not in the history: "The analysis names commit <c>, which is not in the history of the code" |
| Read the commits and the issues | the product | the place in the code | the commits that made it as it is, and the issues they were for | an issue cannot be read: no message, because the analysis names it as not read and goes on (A99) |
| Show the analysis | the product | an analysis of a change | the page | a changed page left out: "This run changed <page>, and the page to approve does not name it"; a page this run did not change: "The page to approve names <page> as changed, and this run did not change it"; a rule the model does not hold: "The page to approve quotes a rule that <page> does not hold" |
| Approve the analysis | product owner, developer, tester | an explicit yes, or what is wrong | the go-ahead, or the analysis put right and shown again | the reply decides nothing: no message, because Garura asks again, saying what each choice changes; changed since the yes: "You said yes on <date>. Then: <old>. Now: <new>." |

The wording of these messages is Garura's own (A86), except for a change after the yes, whose words the product owner approved for risky work [13]; /fix-work shows that same message.

## Sources
- [1] person: statement-2026-12-29.md:4
- [2] person: statement-2026-12-29.md:5
- [3] person: statement-2026-12-29.md:14
- [4] person: statement-2026-12-29.md:29
- [5] person: statement-2026-12-29.md:19
- [6] person: statement-2026-12-29.md:20
- [7] person: statement-2026-12-29.md:21
- [8] person: statement-2026-12-29.md:27
- [9] person: statement-2026-12-29.md:15
- [10] person: statement-2026-12-29.md:22
- [11] person: statement-2026-12-29.md:10
- [12] person: statement-2026-12-29.md:11
- [13] person: statement-2026-12-25-approved-risk.md:23
- [14] person: statement-2026-12-29-corrections.md:5
- [15] person: statement-2026-12-29-corrections.md:9
- [16] person: statement-2026-12-29-corrections.md:8
- [17] person: statement-2026-12-29-corrections.md:7
- [18] person: statement-2026-12-29-where-it-came-from.md:6
- [19] person: statement-2026-12-29-where-it-came-from.md:7
- [20] person: statement-2026-12-29-where-it-came-from.md:8

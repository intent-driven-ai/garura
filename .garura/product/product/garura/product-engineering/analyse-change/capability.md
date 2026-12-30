# Capability: Analyse a change before it is built

Serves: bi-38

Before anything is built, one analysis says what changes and why, and a person approves it on one page [1] [2] [3].

**For:** a product owner with a new requirement; a developer or a tester with a defect [1].
**In:** the analysis in /specify-product and in /fix-work, and the page that shows it [1] [5] [6].
**Out:** the yes to each feature by name, which comes after this page [6]; the pages of the map and of each capability of a model written from code [7]; a command that starts work on an issue, which will use the analysis later [8]; giving the agents of /build-work their part [14].
**Never:** fills the page from the README or the list of assumptions [2] [9]; shows the builder the tests that will be written [10].

## Rules

- An analysis opens with two or three sentences on what the person approves [15].
- The analysis of a new requirement has all seven parts, in this order [18] [22]:
  1. Expectations: the new tests, in plain words.
  2. Context: each source that was needed and what it gave, and what the product does today.
  3. Where it came from: the commits and issues that made the product as it is there [19] [20].
  4. Changes to the intent: which intent, in its own words, and what it says afterwards.
  5. The approach: first the gap between today and what should be.
  6. The blast radius: what else is reached, and which tests that are there are rewritten and why, or only run.
  7. Assumptions: each marked as suggested by a source or made up.
- The analysis of a fix is short [21]. It says:
  - what is wrong and why;
  - where it came from;
  - what will change;
  - the new tests, and each test that is rewritten;
  - what the analyst assumed.
- Any other part stands in a fix only when that fix needs it. The page leaves out what is not there [21].
- No part has a limit of size [16].
- Open questions stand after the parts [12].
- Findings of a review that are fixed together have one analysis, one page and one yes [17].
- In a fix, the test writer and the builder each get only their part [10].

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Analyse a change | the product | the requirement or the defect, the code, the tests, the commits and issues; the model, for a fix only when it is needed | an analysis of a change | a part is missing: "The analysis has no part <name>"; no opening: "The analysis does not open by saying what the person approves"; an approach with no source: "The approach rests on <what>, which has no source, and Assumptions does not say so"; no gap: "The analysis does not say <how it works today, how it should work, or the gap>"; a commit not in the history: "The analysis names commit <c>, which is not in the history of the code" |
| Read the commits and the issues | the product | the place in the code | the commits that made it as it is, and the issues they were for | an issue cannot be read: no message, because the analysis names it as not read and goes on (A99) |
| Show the analysis | the product | an analysis of a change | the page | a changed page left out: "This run changed <page>, and the page to approve does not name it"; a page this run did not change: "The page to approve names <page> as changed, and this run did not change it"; a rule the model does not hold: "The page to approve quotes a rule that <page> does not hold" |
| Approve the analysis | product owner, developer, tester | an explicit yes, or what is wrong | the go-ahead, or the analysis put right and shown again | the reply decides nothing: no message, because Garura asks again, saying what each choice changes; changed since the yes: "You said yes on <date>. Then: <old>. Now: <new>." |

These messages are Garura's own words (A86), except the one for a change after the yes, which the product owner approved [13].

## Sources
- [1] person: statement-2026-12-29.md:4
- [2] person: statement-2026-12-29.md:5
- [3] person: statement-2026-12-29.md:14
- [5] person: statement-2026-12-29.md:19
- [6] person: statement-2026-12-29.md:20
- [7] person: statement-2026-12-29.md:21
- [8] person: statement-2026-12-29.md:27
- [9] person: statement-2026-12-29.md:15
- [10] person: statement-2026-12-29.md:22
- [12] person: statement-2026-12-29.md:11
- [13] person: statement-2026-12-25-approved-risk.md:23
- [14] person: statement-2026-12-29-corrections.md:5
- [15] person: statement-2026-12-29-corrections.md:9
- [16] person: statement-2026-12-29-corrections.md:8
- [17] person: statement-2026-12-29-corrections.md:7
- [18] person: statement-2026-12-29-where-it-came-from.md:6
- [19] person: statement-2026-12-29-where-it-came-from.md:7
- [20] person: statement-2026-12-29-where-it-came-from.md:8
- [21] person: statement-2026-12-30.md:12
- [22] person: statement-2026-12-30.md:13

# Capability: Analyse a change before it is built

Serves: bi-38

Before anything is built, one analysis says what changes and why, and a person approves it on one page [1] [2] [3].

**For:** a product owner who asks for a change of the model; a developer or a tester with a defect [1].
**In:** the analysis in /specify-product and in /fix-work, and the page that shows it [1] [5] [6].
**Out:** the pages of a model written from code, which are the map, the page of each capability and the pages where its features are confirmed by name [7] [24]; a command that starts work on an issue, which will use the analysis later [8]; giving the agents of /build-work their part [14].
**Never:** fills the page from the README's summary or the list of assumptions, save for their lines that changed [2] [9] [23]; shows the builder the tests that will be written [10].

## Rules

- A change of the model is whatever a product owner asks of /specify-product that changes it: a new requirement, an enhancement or a change of mind. Each gets the same analysis and the same page [18] [19] [22].
- The analysis of a change of the model says, in this order, and with no other opening [18] [19]:
  - What is asked, and what kind of ask it is.
  - Why it is needed, with the source of the reason and its words, or that nothing says why.
  - What was done and decided about it before.
  - What changes in the model, found by comparing the model before and after the run [20].
- The analysis of a fix opens with two or three sentences on what the person approves [15]. It is short [21], and then says:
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
| Analyse a change | the product | the requirement or the defect, the code, the tests, the commits and issues; the model, for a fix only when it is needed | an analysis of a change | a part is missing: "The analysis has no part <name>"; no opening: "The analysis does not open by saying what the person approves"; an approach with no source: "The approach rests on <what>, which has no source, and Assumptions does not say so"; a commit not in the history: "The analysis names commit <c>, which is not in the history of the code"; a reason that its source does not hold: no message, because it is put right before a person reads the page |
| Read the commits and the issues | the product | the place in the code | the commits that made it as it is, and the issues they were for | an issue cannot be read: no message, because the analysis names it as not read and goes on (A99) |
| Show the analysis | the product | an analysis of a change | the page | none |
| Approve the analysis | product owner, developer, tester | an explicit yes, with it a no to a feature and the reason [25], or what is wrong | the go-ahead, or the analysis put right and shown again | the reply decides nothing: no message, because Garura asks again, saying what each choice changes; a feature is refused with no reason: no message, because Garura asks for the reason and records nothing before it has one; changed since the yes: "You said yes on <date>. Then: <old>. Now: <new>." |

These messages are Garura's own words (A86), except the one for a change after the yes, which the product owner approved [13].

## Sources
- Checked against: garura df89daaad418965593575b0ca7e90f65cfead100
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
- [18] person: statement-2026-12-30-design.md:9-12
- [19] document: garura:docs/adr/086-the-product-manager-hands-over-a-short-page-of-what-changes-in-the-product-model.md:23-27
- [20] person: statement-2026-12-30-design.md:13
- [21] person: statement-2026-12-30.md:12
- [22] person: statement-2026-12-30-design.md:25
- [23] person: statement-2026-12-30-design.md:19
- [24] person: issue-1283.md:17
- [25] person: issue-1283.md:15

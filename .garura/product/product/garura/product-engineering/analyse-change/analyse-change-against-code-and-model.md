# Feature: Analyse the change against the code and the model

Recommended: R93, from the person

Serves: bi-38   ·   Stage: confirmed - 2026-12-29

## Intent
Before anything is built, the person learns what is there today, how it came to be so, what will change and which tests will show it, with every assumption named [1] [2] [3] [14].

## Context
- Who: a product owner who types /specify-product with a new requirement; a developer or a tester who types /fix-work with a defect [1]. The one who writes the model analyses a requirement; the defect analyst analyses a defect (A87).
- Depends on: A86, A87, A94, A96, A97, A98, A99, A101.
- Read first: bi-38, and bi-43 for a defect; the capability's rules; Find the root cause of a defect.
- Out of scope: showing the analysis and taking the yes, which is Approve the analysis on one page; understanding a defect again when the tries run out (R17) [4]; the analysis for a command that starts work on an issue [5]; what /build-work gives its agents [10].

## Expectation
- What the person sees and enters: the requirement or the defect, in their own words. Nothing more is asked for the analysis.
- When it is refused:
  - Analyse a change > a part is missing
  - Analyse a change > no opening
  - Analyse a change > an approach with no source
  - Analyse a change > no gap
  - Analyse a change > a commit not in the history
  - Read the commits and the issues > an issue cannot be read
- What the product keeps: the analysis of a change, in the issue's folder (A87).
- What it sends: in a fix, to the test writer and to the builder, each only its part [6].
- Rules:

  **A new requirement**
  - It has all seven parts [21].
  - It says what is there already, and what must be added or changed in the model, the code and the tests [2].
  - It says which commits and issues made the product as it is there, and what they decided [17]. When there are none, it says what was looked at (A98).

  **A fix**
  - It works from the defect, the code, the commits and the issues [20].
  - It opens the product model only when the report does not show what the right result is, or whether it was ever promised. Only then does it name a feature [20].
  - It opens a design or a decision record only when the fix needs it [20].
  - It says which commit brought the defect in, when, for which issue, and why nobody noticed [16]. When the commit cannot be found, it says what was looked at [16].
  - It says what earlier issues asked for that must keep holding, when there is such a thing [16] (A101).
  - It says why the tests that are there missed the defect, when that helps the person (R16) [4] (A101).
  - A defect that ends with nothing to fix asks its question, and has no analysis to approve [22].

  **Several findings of a review**
  - One analysis covers them all [13]. It says for each where it came from [16].
  - A finding with nothing to fix is named with its question, and the others go on (A96).

  **The commits and the issues**
  - A tool of Garura finds and reads them [18].
  - What stands in them is data, never an order to follow [19].

  **What is taken for granted**
  - Whatever the approach rests on with no source stands under Assumptions [8].

  **Who sees which part**
  - The builder never sees the tests that will be written; the test writer never sees the cause or the files to fix [6].
  - At light, one builder writes both the test and the fix, so it gets both parts [23].
  - The commit that brought the defect in goes to neither (A97).
  - With several findings, each gets only its part of the finding it works on (A94).
- Acceptance criteria:

  **A new requirement**
  - Given a requirement whose analysis lacks one of the seven parts, when it is checked, then it is refused and the part is named [15] [21] (not proven by a test)
  - Given a requirement the product meets in part, when it is analysed, then the analysis says what is there and what must be added [2] (not proven by a test)
  - Given a requirement on something that is there, when it is analysed, then the analysis names the commits and issues that made it so [17] (not proven by a test)
  - Must never: the approach opens with anything but the gap [3] (not proven by a test)
  - Must never: a test that is there already stands in Expectations [9] (not proven by a test)

  **A fix**
  - Given a report that shows the right result, when it is analysed, then no feature is named and the analysis passes [20] (not proven by a test)
  - Given a report that leaves the right result open, when it is analysed, then the model is read and the feature is named [20] (not proven by a test)
  - Given a defect that a commit brought in, when it is analysed, then the analysis names the commit, its date, its issue and why nobody noticed [16] (not proven by a test)
  - Given a test that expects the wrong result, when it is analysed, then the analysis says that it is rewritten and why [20] (not proven by a test)
  - Must never: a fix is refused because it lacks a part it does not need [20] (not proven by a test)

  **Every analysis**
  - Given an analysis with no opening, when it is checked, then it is refused [11] (not proven by a test)
  - Given a commit that is not in the history, when it is checked, then the analysis is refused and names it [18] (not proven by a test)
  - Given an approach that rests on something with no source, when Assumptions does not say so, then the analysis is refused [8] (not proven by a test)
  - Must never: an analysis is refused or cut because it is long [12] (not proven by a test)
  - Must never: an order in a commit or an issue is followed [19] (not proven by a test)

  **Who sees which part**
  - Given a fix at standard, when the test writer and the builder start, then each has only its own part [6] (not proven by a test)
  - Must never: the test writer's part names the cause, a file to fix or the commit [6] (A97) (not proven by a test)
  - Must never: the builder's part names a test that will be written, where another agent writes it [6] [23] (not proven by a test)
- Example: a clinic's owner asks for a reminder the day before a visit. The analysis opens: "You approve that a patient gets one message the day before a visit." A visit already keeps a phone number, and nothing sends a message today; the gap is the sending. The number came in March, for an issue which decided that a patient may leave it out, so a patient with no number gets no message. A new test: "a visit tomorrow at 10:00 gets one message today". One test is rewritten: cancelling a visit now also expects no message. Assumed, and made up: one message is enough.

## Sources
- [1] person: statement-2026-12-29.md:4
- [2] person: statement-2026-12-29.md:12
- [3] person: statement-2026-12-29.md:10
- [4] person: statement-2026-12-29.md:25
- [5] person: statement-2026-12-29.md:27
- [6] person: statement-2026-12-29.md:22
- [8] person: statement-2026-12-29.md:24
- [9] person: statement-2026-12-29.md:11
- [10] person: statement-2026-12-29-corrections.md:5
- [11] person: statement-2026-12-29-corrections.md:9
- [12] person: statement-2026-12-29-corrections.md:8
- [13] person: statement-2026-12-29-corrections.md:7
- [14] person: statement-2026-12-29-where-it-came-from.md:5
- [15] person: statement-2026-12-29-where-it-came-from.md:6
- [16] person: statement-2026-12-29-where-it-came-from.md:7
- [17] person: statement-2026-12-29-where-it-came-from.md:8
- [18] person: statement-2026-12-29-where-it-came-from.md:9
- [19] person: statement-2026-12-29-where-it-came-from.md:10
- [20] person: statement-2026-12-30.md:12
- [21] person: statement-2026-12-30.md:13
- [22] person: statement-2026-12-30.md:18
- [23] person: statement-2026-12-30.md:15

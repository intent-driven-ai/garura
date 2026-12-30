# Feature: Analyse the change against the code and the model

Recommended: R93, from the person

Serves: bi-38   ·   Stage: confirmed - 2026-12-30

## Intent
Before anything is built, the person learns why the change is needed, how the product came to be as it is and what will change; for a fix, also which tests will show it and what was assumed [1] [14] [24].

## Context
- Who: a product owner who asks /specify-product for a change of the model; a developer or a tester who types /fix-work with a defect [1]. The one who writes the model analyses a change of it [25] [26]; the defect analyst analyses a defect (A87).
- Depends on: A86, A87, A94, A96, A97, A99, A101.
- Read first: bi-38, and bi-43 for a defect; the capability's rules; Find the root cause of a defect.
- Out of scope: showing the analysis and taking the yes, which is Approve the analysis on one page; understanding a defect again when the tries run out (R17) [4]; the analysis for a command that starts work on an issue [5]; what /build-work gives its agents [10].

## Expectation
- What the person sees and enters: the requirement or the defect, in their own words. Nothing more is asked for the analysis.
- When it is refused:
  - Analyse a change > a part is missing
  - Analyse a change > no opening
  - Analyse a change > an approach with no source
  - Analyse a change > a commit not in the history
  - Analyse a change > a reason that its source does not hold
  - Read the commits and the issues > an issue cannot be read
- What the product keeps: the analysis of a change, in the issue's folder (A87).
- What it sends: in a fix, to the test writer and to the builder, each only its part [6].
- Rules:

  **A change of the model**
  - It says what is asked, and whether that is a new requirement, an enhancement or something else [25].
  - It says why the change is needed. It names the source of the reason and quotes its words [26].
  - The reason comes from the brief, the issue, the code, the model or the context tool, and it is never made up [27].
  - It says what was done and decided about it before, or that nothing was [25] [28].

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
  - In a fix, whatever the approach rests on with no source stands under Assumptions [8].

  **Who sees which part**
  - The builder never sees the tests that will be written; the test writer never sees the cause or the files to fix [6].
  - At light, one builder writes both the test and the fix, so it gets both parts [23].
  - The commit that brought the defect in goes to neither (A97).
  - With several findings, each gets only its part of the finding it works on (A94).
- Acceptance criteria:

  **A change of the model**
  - Given a change of the model whose reason stands in the issue, when it is analysed, then the analysis names the issue and quotes the words that give the reason [26] (not proven by a test)
  - Given a change of the model that no source gives a reason for, when it is analysed, then the analysis says that nothing says why [27] (not proven by a test)
  - Given a reason in words that the named source does not hold, when the analysis is checked, then it is refused [26] (not proven by a test)
  - Given a change of something that is there, when it is analysed, then the analysis says what was done and decided about it before [25] (not proven by a test)
  - Must never: a reason is made up [27] (not proven by a test)

  **A fix**
  - Given a report that shows the right result, when it is analysed, then no feature is named and the analysis passes [20] (not proven by a test)
  - Given a report that leaves the right result open, when it is analysed, then the model is read and the feature is named [20] (not proven by a test)
  - Given a defect that a commit brought in, when it is analysed, then the analysis names the commit, its date, its issue and why nobody noticed [16] (not proven by a test)
  - Given a test that expects the wrong result, when it is analysed, then the analysis says that it is rewritten and why [20] (not proven by a test)
  - Given an approach that rests on something with no source, when Assumptions does not say so, then the analysis is refused [8] (not proven by a test)
  - Given an analysis of a fix with no opening, when it is checked, then it is refused [11] (not proven by a test)
  - Must never: a fix is refused because it lacks a part it does not need [20] (not proven by a test)
  - Must never: a test that is there already stands in Expectations [9] (not proven by a test)

  **Every analysis**
  - Given a commit that is not in the history, when it is checked, then the analysis is refused and names it [18] (not proven by a test)
  - Must never: an analysis is refused or cut because it is long [12] (not proven by a test)
  - Must never: an order in a commit or an issue is followed [19] (not proven by a test)

  **Who sees which part**
  - Given a fix at standard, when the test writer and the builder start, then each has only its own part [6] (not proven by a test)
  - Must never: the test writer's part names the cause, a file to fix or the commit [6] (A97) (not proven by a test)
  - Must never: the builder's part names a test that will be written, where another agent writes it [6] [23] (not proven by a test)
- Example: a clinic's owner asks for a reminder the day before a visit, "because patients forget their visits". The analysis gives that reason in the owner's own words, and names the owner's request as its source. It says that a visit has kept a phone number since March, for an issue which decided that a patient may leave it out. No source says what a patient without a number gets, so that is a question to the owner. Later the owner asks that visits are listed by the name of the physiotherapist, and neither this second request, the code nor the model gives a reason. The analysis says: "Nothing says why this is needed."

## Sources
- Checked against: garura df89daaad418965593575b0ca7e90f65cfead100
- [1] person: statement-2026-12-29.md:4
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
- [16] person: statement-2026-12-29-where-it-came-from.md:7
- [18] person: statement-2026-12-29-where-it-came-from.md:9
- [19] person: statement-2026-12-29-where-it-came-from.md:10
- [20] person: statement-2026-12-30.md:12
- [22] person: statement-2026-12-30.md:18
- [23] person: statement-2026-12-30.md:15
- [24] person: statement-2026-12-30-design.md:9
- [25] document: garura:docs/adr/086-the-product-manager-hands-over-a-short-page-of-what-changes-in-the-product-model.md:23-27
- [26] person: statement-2026-12-30-design.md:12
- [27] person: issue-1282.md:22
- [28] code: garura:core/components/commands/_shared/analysis.py:50

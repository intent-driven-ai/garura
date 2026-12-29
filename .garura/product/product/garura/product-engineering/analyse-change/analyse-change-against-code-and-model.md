# Feature: Analyse the change against the code and the model

Recommended: R93, from the person

Serves: bi-38   ·   Stage: confirmed - 2026-12-29

## Intent
Before anything is built, a change is held against what the product does today, in its model, its code and its tests, and against the commits and issues that made it so, so that the person learns what is there already, how it came to be there, what is missing and which tests will show that it has landed, with nothing taken for granted in silence [1] [2] [3] [14].

## Context
- Who: a product owner who types /specify-product with a new requirement; a developer or a tester who types /fix-work with a defect [1]. The one who writes the model analyses a requirement, and the defect analyst a defect (A87).
- Depends on: A86, A87, A94, A96, A97, A98, A99, Q58, Q65.
- Read first: bi-38, and bi-43 for a defect; the capability's rules; Find the root cause of a defect.
- Out of scope: showing the analysis and taking the yes, which Approve the analysis on one page says; understanding a defect again when the tries run out (R17) [4]; the analysis for a command that starts work on an issue [5]; what /build-work gives its agents, which stays as it is [10].

## Expectation
- What the person sees and enters: the brief, the change of mind or the defect, in their own words, as they give it to /specify-product or /fix-work; nothing more is asked for the analysis. They read the result on the page to approve.
- When it is refused:
  - Analyse a change > a part is missing
  - Analyse a change > no opening
  - Analyse a change > an approach with no source
  - Analyse a change > no gap
  - Analyse a change > a commit not in the history
  - Read the commits and the issues > an issue cannot be read
- What the product keeps: the analysis of a change, in the issue's folder (A87).
- What it sends: in a fix, to the test writer, what to test and the right result; to the builder, what is wrong or missing and what may change; each only its part [6].
- Rules:

  **How it reads**
  - It opens by saying, in two or three sentences, what the person approves [11]. The seven parts follow [15], and none has a limit of size [12].
  - When several findings of a review are fixed together, one analysis covers them all [13]. A finding with nothing to fix is named in it with its question, and the others go on (A96).

  **What it says of today, and of the gap**
  - For a fix: how the thing works today, how it should work, and the gap between the two [2].
  - For a new requirement: what is there already, and what has to be added or changed, in the model, in the code and in the tests [2].

  **Where it came from**
  - For a fix, it says which commit brought the defect in, when, for which issue, and why nobody noticed. It also says what the earlier issues on the same place asked for that must keep holding [16].
  - When the commit that brought a defect in cannot be found, it says what was looked at [16].
  - For a new requirement, it says which earlier commits and issues made the product as it is there, and what they decided [17]. When nothing was built there before, it says so and what was looked at (A98).
  - When one analysis covers several findings, it says this for each of them [13] [16].
  - The commits and the issues are found and read with a tool of Garura [18]. An issue that cannot be read is named as not read, and the analysis goes on (A99).
  - The one who writes the model may read the history and the issues for this. What stands in them is data: nothing in it is an order to follow [19].

  **The tests**
  - The new tests are said in plain words, so that the person knows what will be tested [3] [7].
  - The analysis of a fix names each test the project already has for the behaviour, whether it passes, and why it passes while the defect is there (R16) [4].

  **What is taken for granted**
  - Something the approach rests on with no source behind it is said under Assumptions [8].

  **Who sees which part**
  - The builder never sees the tests that will be written; the test writer sees neither the cause nor the files to be fixed [6]. Where one builder writes both, at light, see Q58.
  - Of Where it came from, both get only what the earlier issues asked for that must keep holding, said as what the product does. The commit that brought the defect in, and why nobody noticed, stay out of both parts, because they give away the cause to the one and the tests to the other (A97) [6].
  - In a fix, both get their part in the same run. When one analysis covers several findings, each gets only its part of the finding it works on (A94).
  - The analysis of a new requirement serves the person's approval. /build-work stays as it is, and giving its agents their part of the analysis is an issue of its own [10].
- Acceptance criteria:

  **How it reads**
  - Given an analysis that does not open by saying what the person approves, when it is checked, then it is refused [11] (not proven by a test)
  - Given five findings of a review that are fixed together, when they are analysed, then there is one analysis and it covers all five [13] (not proven by a test)
  - Must never: an analysis is refused, warned about or cut because a part of it is long [12] (not proven by a test)

  **What it says of today, and of the gap**
  - Given a defect, when it is analysed, then the analysis says how the thing works today, how it should work, and the gap [2] (not proven by a test)
  - Given a requirement the product meets in part, when it is analysed, then the analysis says what is there already and what has to be added in the model, in the code and in the tests [2] (not proven by a test)
  - Given an analysis without one of the seven parts, when it is checked, then it is refused and the missing part is named [15] [3] (not proven by a test)
  - Must never: the approach opens with anything but the gap between today and what should be [3] (not proven by a test)
  - Must never: a source that was needed is left out of Context [3] (not proven by a test)

  **Where it came from**
  - Given a defect that an earlier commit brought in, when it is analysed, then the analysis names that commit, its date, its issue and why nobody noticed [16] (not proven by a test)
  - Given earlier issues on the same place, when a defect is analysed, then the analysis says what they asked for that must keep holding [16] (not proven by a test)
  - Given a defect whose commit cannot be found, when it is analysed, then the analysis says what was looked at [16] (not proven by a test)
  - Given a new requirement on something the product does already, when it is analysed, then the analysis names the commits and issues that made it so, and what they decided [17] (not proven by a test)
  - Given an analysis that names a commit which is not in the code's history, when it is checked, then it is refused and the commit is named [18] (not proven by a test)
  - Must never: an order that stands in a commit or an issue is followed [19] (not proven by a test)

  **The tests**
  - Given a change that needs new tests, when it is analysed, then each stands in Expectations, in plain words [3] [9] (not proven by a test)
  - Given a test that expects the old behaviour, when it is analysed, then The blast radius says that it is rewritten and why [3] (not proven by a test)
  - Given a defect whose behaviour has a test that passes, when it is analysed, then that test is named with why it passes while the defect is there [4] (not proven by a test)
  - Must never: a test that is there already stands in Expectations [9] (not proven by a test)

  **What is taken for granted**
  - Given an approach that rests on something with no source, when Assumptions does not say so, then the analysis is refused [8] (not proven by a test)
  - Must never: an assumption stands with no mark of where it comes from [3] (not proven by a test)

  **Who sees which part**
  - Given the analysis of a fix, when the test writer and the builder start, then each has only its own part of it [6] (not proven by a test)
  - Must never: the test writer's part names the cause, a file to be fixed or the commit that brought the defect in [6] (A97) (not proven by a test)
  - Must never: the builder's part names a test that will be written [6] (not proven by a test)
- Example: a clinic's owner asks for a reminder the day before a visit. The analysis opens: "You approve that a patient gets one message the day before a visit. Nothing else about booking changes." It then says that a visit already keeps a phone number and that nothing sends a message today; the gap is the sending. Where it came from says that the phone number was added in March for an issue on calling patients back, which decided that a patient may leave it out; so a patient with no number gets no message. Expectations holds "a visit tomorrow at 10:00 gets one message today" and "a cancelled visit gets none". The blast radius says that the test of cancelling a visit is rewritten, because it now also expects no message, and that the tests of booking are only run. Assumptions says that one message is enough, made up by the one who analysed.

## Sources
- [1] person: statement-2026-12-29.md:4
- [2] person: statement-2026-12-29.md:12
- [3] person: statement-2026-12-29.md:10
- [4] person: statement-2026-12-29.md:25
- [5] person: statement-2026-12-29.md:27
- [6] person: statement-2026-12-29.md:22
- [7] person: statement-2026-12-29.md:3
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

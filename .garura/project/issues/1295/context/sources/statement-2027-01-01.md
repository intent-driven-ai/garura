# What the product owner said about /learn-work, 2027-01-01

On the intent, context and expectation of /learn-work, word for word:

Under the limit, the hidden eval line is useless, and that should be removed. Failure is all wrong. This is learn work. Learn work fundamentally fails when there is something to be learned and it fails to identify that. Learn work fails if it is putting the learnings and facts into wrong categories. Those are two fundamental ways learn work fails.

Context: It is going to be run only by the tech lead, not even by a product owner. They are the only ones who, as a subagent, should be running this because we're no longer learning product models. The context needs to be clear and come from the commits where the issue work was carried, specifically only in that, not the entire codebase. It then needs to read the short-term context, where all the work, evidence, and any ADR that is being done are stored. What it needs to read next is the project context to understand the current memory and find the gaps. Those are the three contexts, not the four that you are saying or writing.

These scenarios 22 are wrong. The expectation is much simpler: we are able to identify facts from the current design of work that can be added to the project context using the project context tool, do not already exist, and are meaningful to the user.

That's what the expectation is, and that's what we have to write the test for. The expectations lead to creating tests.

The test for this tool has to be: let's say we create a new function with a new coding standard or a pattern. After we learn work, that pattern should get into my project context. If it does not, then learn work fails. If I then write another test with the same pattern, there should be nothing to be learned. That's all. We don't need this many expectations.

On the text in approved-ice-2027-01-01.md: "ice approved."

# What the product owner approved after that, 2027-01-01, with the words "yes, approved."

- The tech lead replaces the lessons analyst in every step of /learn-work: it finds the lessons, and drafts the decision records after the yes. The lessons analyst is deleted.
- Only the commits of the issue and its short-term context are collected. Comments on the pull request are no longer a source of lessons. Review verdicts and accepted findings are still read, only for the UAT sign-off.
- The tech lead reads the project context, finds the gaps, and drafts only what is missing there.
- When one lesson cannot be judged, the others go on, and the page names that one; it is not written and not counted as learned. When none can be judged, the run stops and says so (#1246).
- The context tool compares a lesson with the project context only, the project's own decision records and written standards counted in, and no longer with Phoenix context. It accepts a page named by its title (#1246).
- A practice no longer waits for a second issue. This replaces the answer to Q74 in that one point: a practice that one issue showed is learned at once, after the person's yes. Where a practice is kept stays as it is.
- The one page with the person's yes, decision records that stay proposed, the UAT sign-off, the submission to Phoenix context, and the checks for secrets and names stay as they are.
- The pages of the product model on /learn-work change first.

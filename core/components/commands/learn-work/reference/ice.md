# learn-work: intent, context, expectation

## Intent

Goal: after work merges, the project's context learns from it the patterns, the standards and whatever else it can store, each
lesson with the code to follow, and the person who approves it understands what is learned and why. A choice that is hard to undo becomes a proposed decision record. And record the person's acceptance of the work. Steps 7 and 10 of doneness.

Limits:
- The command holds the workflow: the steps, the stop and the checks. Sub-agents do the work, and it never calls another command.
- The tech lead finds the lessons and drafts them. The tool of the project context says of each one whether it is worth learning, and why.
- What the product does is no lesson, and the product model is neither read nor changed.
- A lesson rests on the commits of the issue's work and on the issue's short-term context. The message of a commit and a doc are no source. Few lessons, or none, is a good result.
- A person's yes on one page comes before anything is written; `human.learn-work` turns that stop on or off, and turned off is a standing yes.
- Each lesson is a rule, "When X, do Y, because Z". For the person it says three things in plain words: the learning, why it is this kind, and why the project should learn it.
- The kind decides where a lesson is kept: a standard, a practice, a design, the meaning of a word, a template, or an architecture decision.
- Nothing is written to Phoenix context; `--promote-to-phx` only submits.
- A decision record is drafted after the yes and stays proposed. The UAT sign-off is the person's own words.

Fails if:
- the work holds something to learn, and `/learn-work` does not find it;
- `/learn-work` puts a learning or a fact in the wrong category.

## Context

Who runs it: the tech lead, as a sub-agent, and nobody else.

What it reads, in this order:
1. The commits of the issue's work. Only what those commits changed, never the whole codebase.
2. The issue's short-term context. The work, the evidence and any ADR made for the issue are kept there.
3. The project context. It shows what the project already knows, so that the tech lead can find the gaps.

What it writes: the lessons in the project context, proposed decision records, one UAT comment on the issue, its own run record, and its mark in the folder of each issue it learned from.

## Expectation

We expect `/learn-work` to find facts in the work just done that are not in the project context yet and mean something to the user, and to add them there with the tool of the project context.

- Scenario: S1 — we create a new function that follows a new coding standard or a new pattern. When `/learn-work` has run and the person has said yes, that standard or pattern is in the project context, in the right category. If it is not, `/learn-work` has failed.
- Scenario: S2 — we then write another function with the same pattern and run `/learn-work` again. There is nothing to learn, and it says so.
- Scenario: S3 — we run `/learn-work` over several issues, and it finishes: the lessons were written, there was nothing to learn, or the person turned them down. Each of those issues then counts as learned from. A run that stopped before that leaves every issue as it was.

# Design (approved 2026-12-24): /learn-work builds the project's context and product model from what was built (#1198)

## Who does what
/learn-work is a workflow. It starts sub-agents, runs scripts and asks the person. It never calls another command, and
/specify-product does not change.

1. The lessons analyst collects what happened, with the collecting script: the changed files, commits, notes, answers and
   corrections, as numbered facts. Never the hidden eval, nor what an earlier /learn-work run left. At most 200,000
   characters of changes in a run; the files changed by the most issues come first, and what was left out is named.
2. The same analyst drafts the lessons and lists what the product now does differently. It compares nothing.
3. A script checks the drafts: evidence, shape, no names, nothing of the hidden eval.
4. The context tool decides on each lesson: new, out of date, already said, seen on one issue only, or not a lesson. The
   product manager decides on each product change: a page is wrong, a feature is missing, the model says it already, or it
   is not about the product. Each answer has its reason. A project with no product model skips the second, and says so.
5. One page, one yes. Then the context tool writes the context, a new analyst drafts the decision records as proposed, and
   a new product manager writes the model's pages, which the model's own check reads.
6. When everything is turned down, by the two or by the person, the run says why, writes nothing and closes as done.

The shelves are standards, design, work-intelligence and templates, each a folder of core/context. Older pages stay where
they are. A page that is out of date has only its outdated section replaced. What was seen on one issue waits in that
issue's context/seen-once.json, which no role reads.

## The changelog
/merge-work's script writes one line under Unreleased before the review, so it merges in the same pull request. The page
shows it, and a commit that only adds changelog lines keeps an approval. Two branches that each added a line keep both.

## Answers of the product owner
1. Learning needs a yes; the setting human.learn-work turns that on or off.
2. A script writes the changelog line. How it writes comes from the project's context, through the context tool: it is work
   intelligence, so the script adapts to the project.
3. A project with no CHANGELOG.md gets one.
4. A decision record: a command never calls another command. Sub-agents do the work of a command.

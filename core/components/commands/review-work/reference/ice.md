# review-work: intent, context, expectation

## Intent

Goal: put an issue's committed work up for review as one pull request, and give it a verdict
from reviewers who did not write it, so a person knows before merging whether the change is
safe to land and what must change first. This is step 6 of doneness: reviewed.

Limits:
- Only committed, finished work goes up: a clean tree, every task ticked unless the person
  named the part to review, and a branch ahead of its base.
- Each reviewer judges the change in a fresh context, from the change, the feature pages and
  the design alone; none sees another's findings, the author's reasoning or the hidden eval.
- The verdict follows a written rule, not a mood: any must-fix finding, any weakening of the
  quality bar or any promised criterion with no test means changes are requested.
- The verdict is said once, on the pull request, in plain words, worst problem first.
- The change is never merged here; a person merges it.

Fails if:
- a branch was pushed or a pull request opened while the tree was dirty or a task was open
  that the person had not left out;
- a pull request carries no `Closes #<n>`, or a second pull request was opened for the branch;
- a reviewer was handed another reviewer's findings, the self-review, the pull request's text,
  commit messages, the builder's run records or anything from the issue's `eval/` folder;
- the verdict reads approve while a Critical or Required finding, a floor-guard hit or an
  uncovered criterion stands, or while a reviewer's report is missing;
- the same commit got two verdict comments, or the pull request was merged.

## Context

- Who runs it: a developer or a tech lead, on the issue's branch, after `build-work` (or
  `fix-work`) committed every task.
- What it reads: `tasks/plan.md`, `tasks/todo.md`, the branch's diff against its base, the
  feature pages the tasks cover, `design/DESIGN.md`, `CONSTRAINTS.md`, and the self-review
  rules and the PR severity taxonomy through the context tool.
- What it never reads or passes on: `.garura/project/issues/<issue>/eval/`.
- What it writes: the pushed branch, one pull request, one review comment on it, the run's
  status (local) and its run record (committed).
- Who works apart: the code reviewer, the security auditor and the coverage reviewer, on
  `models.reviewer`, never the builder's model; the command alone merges their findings.

## Expectation

- Scenario: S1 — a dirty tree, an open task the person did not leave out, or a branch with nothing ahead of its base stops before anything is pushed
- Scenario: S2 — the branch is pushed and one pull request is opened, or the open one updated, with a body built from tasks/plan.md that says what it delivers, the tasks, the criteria covered and Closes #n
- Scenario: S3 — the reviewers run in parallel in fresh contexts and never see each other's findings, the author's reasoning or the hidden eval
- Scenario: S4 — any Critical or Required finding, a floor-guard hit or an uncovered criterion gives changes requested; otherwise the verdict is approve
- Scenario: S5 — the verdict and the findings, worst first, are posted once on the pull request for each commit, and the command never merges
- Scenario: S6 — it works on GitHub and on GitLab through the platform adapter's verbs
- Scenario: S7 — a missing or unreadable reviewer report, or a floor guard that cannot run, gives no verdict and stops for the person
- Scenario: S8 — the reviewers run on models.reviewer, and a reviewer model that is the builder's model stops the run
- Scenario: S9 — the same problem found by two reviewers is reported once, with the worse label and both reviewers named
- Scenario: S10 — in a project with no tracker and no git remote the pull request and the verdict are kept in a local file, and the push is skipped and named in one line
- Scenario: S11 — a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing
- Scenario: S12 — the depth comes from depth.py, never from prose: light has one code reviewer on the five axes and the floor guard, and the comment says what nobody looked at; standard the three reviewers; deep also a second code reviewer on a third model, whose verdict is named; one risky task makes the review at least standard
- Scenario: S13 — with human.review-work on, the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is

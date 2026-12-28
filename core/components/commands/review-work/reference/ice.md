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
  quality bar or any promised criterion with no test, that no person accepted, means changes are
  requested. A pattern match is a hint, never a finding by itself.
- A review settles: the next one checks the last findings and what changed, unless it goes deeper.
- The verdict is said once, on the pull request, in plain words, worst problem first. Merging is a person's act.
- The command holds the workflow, reviewers review, scripts do the rest; a person may accept a finding, and it stays owed.

Fails if:
- a branch was pushed or a pull request opened while the tree was dirty or a task was open
  that the person had not left out;
- a pull request does not name its issue (`Closes #<n>`, or `Issue: <key>`) where that id means the same on its host, holds a number that is another issue's there, or a second pull request was opened for the branch;
- a reviewer was handed another reviewer's findings, the self-review, the pull request's text,
  commit messages, the builder's run records or anything from the issue's `<evidence>/eval/` folder;
- the verdict reads approve while a Critical or Required finding, a floor-guard hit or an
  uncovered criterion that no one accepted stands, or while a reviewer's report is missing;
- an acceptance was recorded that no person made in their own words;
- the same commit got two verdict comments at one depth, or the pull request was merged.

## Context

- Who runs it: a developer or a tech lead, on the issue's branch, once every task is committed.
- What its reviewers read: the branch's diff, the feature pages the tasks cover, `<arch>/DESIGN.md`, `<arch>/CONSTRAINTS.md`,
  and what the context gives each role; its scripts read the issue's `<specs>` and the last verdict.
- What it never reads or passes on: `<evidence>/eval/`.
- What it writes: the pushed branch, one pull request, its review and acceptance comments, `<evidence>` and `<review>`.
- Who works apart: the three reviewers, on `models.reviewer`, never the builder's model.

## Expectation

- Scenario: S1 — a dirty tree, an open task the person did not leave out, or a branch with nothing ahead of its base stops before anything is pushed; an issue with no notes is said in one line and stops nothing
- Scenario: S2 — the branch is pushed and one pull request is opened, or the open one updated, with a body built from <specs>/plan.md that says what it delivers, the tasks, the criteria covered and Closes #n, or no number where the issue lives elsewhere; for a fix with no plan, the body says what the fix commits say and which promise was broken, and the reported defect is what the reviewers hold the change to; with the code in a repository of its own, that repository's host gets the request and the home keeps the record
- Scenario: S3 — the reviewers run in parallel in fresh contexts and never see each other's findings, the author's reasoning or the hidden eval
- Scenario: S4 — any Critical or Required finding, a floor-guard hit or an uncovered criterion that no one accepted gives changes requested; otherwise the verdict is approve; with checks.quality-guard off the guard does not run, and the comment says nobody looked and it stays owed
- Scenario: S5 — the verdict and the findings, worst first, are posted once on the pull request for each commit (again only when a review of it goes deeper), and the command never merges
- Scenario: S6 — it works on GitHub and on GitLab through the platform adapter's verbs
- Scenario: S7 — a missing or unreadable reviewer report, or one an earlier review left, or a floor guard that cannot run, gives no verdict and stops for the person
- Scenario: S8 — the reviewers run on models.reviewer, and a reviewer model that is the builder's model stops the run
- Scenario: S9 — the same problem found by two reviewers is reported once, with the worse label and both reviewers named
- Scenario: S10 — in a project with no tracker and no git remote the pull request and the verdict are kept in a local file, and the push is skipped and named in one line
- Scenario: S11 — at summary and full, a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off. The run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one short record and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in runs/approvals.md at each
- Scenario: S12 — one script decides the settings, never prose: checks.code-reviewers starts one code reviewer (light), the three reviewers (standard) or also a second code reviewer on a third model, whose verdict is named (deep), each at the effort checks.reviewer-thinking gives; at light the security and coverage reviewers read the risky tasks and nothing else; the reviewers run the tests checks.test-scope picks: at changed (the default) those of what the change touched since its merge base, at full or with --rc (a release candidate) the whole suite, and the whole suite, said so, when they cannot be narrowed; the comment says what nobody looked at; a value the person set wins
- Scenario: S13 — with human.review-work on, the person approves one page, whole, that stop_page.py checked, shown exactly as it is: it names every finding the comment will post, worst first
- Scenario: S14 — a match of the mechanical scan is given to the reviewers as a place to look, counts only when one of them reports the same problem, and is listed otherwise under "Worth a look"; lock, generated, minified and vendored files are not scanned; files Garura's own install laid are not reviewed, scanned or guarded, and the comment counts them in one line
- Scenario: S15 — a missing or weak test is Required only when it names a promised criterion that no test would catch breaking; any other is Optional
- Scenario: S16 — a second review of the pull request checks each must-fix finding of the last verdict and the lines changed since, says what is fixed, not fixed and new, and a new finding on unchanged lines is Optional, marked missed last time, unless it is Critical; a review deeper than the last verdict reads the whole change again and says so, and every finding keeps its id
- Scenario: S17 — each must-fix finding offers two ways on, fix or accept with a reason; an acceptance is recorded on the pull request and in the issue's record with who, when and why (a weakened bar with an end date), blocks no longer, is not raised again and stays owed
- Scenario: S18 — no part of the command names a page of the context, no page is copied for it and no gatherer starts: each reviewer asks the context for what its role must know and hands its findings in as one thin form, the self-review and the mechanical scan are scripts, and at summary and full the run proves that each reviewer asked and handed in

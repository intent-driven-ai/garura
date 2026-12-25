# Design (approved 2026-12-24): Garura's home and the team's code apart (#1206), and commits that name an issue only when its id means something (#1207)

A person says once where the code is. Garura's files stay in its home; the branch, the commits, the tests and the merge request go to
the team's repository. When the folder is wrong the run stops and says so, and nothing else is used in its place.

## A real day
The team's issues are in Jira, its code in two GitLab repositories, and Garura's home in a third folder.
1. In the home: `/fix-work PAY-123 the reset link never expires`. It answers "Home: here. Code: web-app, in its own copy for PAY-123, from main."
2. Beside it a second executor fixes PAY-130 in the api, in a copy of its own. Each is judged only by its own changes.
3. The fix is committed on `fix/PAY-123-reset-link-never-expires`, with `Issue: PAY-123`. The notes stay in the home.
4. `/review-work` opens the merge request on web-app's GitLab and posts the verdict there.
5. After the merge `/merge-work` removes the copy, and keeps one that holds unsaved or unpushed work.

## The setting, in the home's .garura/core/config.yaml
```yaml
code:                      # left out when home and code are one folder
  web-app:
    path: ../web-app       # the team's clone, seen from the home
    remote: https://gitlab.example.com/shop/web-app.git
    platform: gitlab       # where its merge requests open: github, gitlab or local
    base: main             # may be left out
    setup: npm ci          # may be left out; run once in each new copy
```
The product model's `repositories` is not the setting: the model knows no host and no folder. Its names must match, and that is how
a product points to its code.

## An executor is one issue in one repository
The product owner, on whether one issue works in one repository at first: "yes. and if 1 issue needs multiple repos, then we spawn
multiple executors, 1 per repo".

| Kept | Where |
|---|---|
| the copy, a git worktree of the team's clone | `.garura/copies/<issue>/<repository>/`, ignored by git |
| the working files of a command | `<context>/<command>@<repository>/` |
| branch, base, start, commits, request, landing | `<evidence>/code/<repository>.json`, committed, with no path of a machine |
| whose session, and what a run left uncommitted | `<checkpoint>/code.json`, on this machine only |

- **Who splits the work:** the delivery lead, in `/shape-work`. Each task of the plan names one repository, and the person approves the
  split with the plan, on the page they approve anyway. `/shape-work` then records which repositories the issue needs. In `/fix-work` the
  defect analyst names the repository of the cause; a defect that must be fixed in two gets one executor for each.
- **How an executor knows its part:** its session is opened for one issue and one repository, and Garura remembers that for the session.
  A person can type it, `--code api`. `/build-work` takes only the tasks of that repository, and one that rests on a task of another
  repository waits until that task is done.
- **When the issue is done:** when every repository it needs has landed. A commit after a landing opens that repository again.
- **Who starts them:** the orchestrator of #1199, one session for each issue and repository. Until then the person does.

The repository is the one typed, else the one the session works in, else the only one the issue has, else the product's, else the only
one set. Otherwise the person is asked once.

## The words, and one way to get both
`home` and `code`. Commands run from the home. `_shared/where.py` gives every script both; `--root` and `--repo` become `--home` and
`--code`, and the old names stay. Another folder than the one set is refused. The linter refuses a script that finds its own folder.
Ids of issues are read from the home's settings.

| Command | Home | Code |
|---|---|---|
| specify-product, design-ux, design-tech | writes the model, the screens, the design | reads |
| shape-work | issue, plan, hidden tests | cuts the branch |
| build-work, fix-work | plan, notes, proofs | tests, code, commits |
| review-work | findings, record | pushes, opens the request, comments |
| merge-work | record, rollback plan | merges, changelog, clears the copy |
| validate-work | hidden tests, verdict | runs the product |
| learn-work | lessons, model | reads the issue's commits |
| view-work | reads | reads |

## When it stops
- "web-app is not at ../web-app. Clone it there, or correct `path` under `code:` in .garura/core/config.yaml."
- "../web-app is not a git repository."
- "../web-app is a clone of shop/old-web, not of shop/web-app."
- "The copy of web-app for PAY-123 is on main, not on fix/PAY-123-reset-link."
- "The copy of web-app for PAY-123 holds changes this work did not make: a.ts. Commit them or take them out."

## Several executors at once
In the code each check looks at its own copy. In the home a run answers for its issue's folder and for what its own agents wrote, by the
session record; another change is named and not blamed. One run at a time changes the model of a product. Claude Code refuses a background
session's writes in a shared folder unless the home's `.claude/settings.json` sets `worktree.bgIsolation` to `none`: the install adds it
where `code:` is set, and says so in one plain line.

## Commits and requests (#1207)
One function decides, for commits, titles, the text of a request and comments: a key when the issues are in Jira; a number when the issue
lives in that same repository on its host, or when there is no git host at all; nothing otherwise. With home and code apart the branch
then has no number either; in one folder it keeps it, because Garura finds the issue by it. The home keeps each issue's
commits and its request, and `/learn-work`, `/view-work` and `/merge-work` read those. A project with local issues and a git host stops
writing `#1`, since it means nothing there.

## What reaches the team's repository
Code, tests, the changelog line when the team keeps a changelog, and the request with its comments. A commit that holds Garura's files is
refused. Agents start in the home, so they have its commands; each brief names the copy, and the team's own CLAUDE.md loads when they
read files there.

## The order, each step landing alone
1. `where.py`, the setting and the copies, not used yet.
2. #1207.
3. `/fix-work`, `/review-work` (with #1155, a fix that has no plan) and `/view-work`.
4. `/merge-work`, which also clears copies.
5. `/shape-work`, `/build-work`, `/validate-work`, `/learn-work`; one test command for each repository; one issue in several repositories.
6. The three design commands.

Until its step lands a command refuses a project with `code:` set. Way back: revert the step. Without `code:` nothing changes, but for `#1` above.

## The proof
A made-up home with two repositories, a made-up Jira and GitLab, two executors at once, and each command run through once with nothing
steered. A test for each stop, and one that no file of Garura is in the team's history. Then the product owner's own next run.

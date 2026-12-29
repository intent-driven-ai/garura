# Feature: Plan an issue once and finish it in every repository it needs

Recommended: R92, from the person

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

## Intent
An issue that needs several repositories gets one plan, is worked in one session for each repository, and counts as done only when the last of them has landed, with each repository checked and the worst verdict shown at the sign-off [1] [2] [3] [4] [5].

## Context
- Who: a tech lead or a developer, who types /shape-work, /build-work or /fix-work in the home (A10) [2] [3] [6]; the product, when a developer's /merge-work lands one repository [7]; a tester, a tech lead or a developer, who types /validate-work in the home [5]; a product owner, a tech lead or a developer, who types /learn-work with their sign-off.
- Depends on: A10, A42, A48, A54, A57, A66, A67, A69, A70, A72, A73, Q48, Q49.
- Read first: bi-49; the capability's rules; fn-break-work-into-tasks; fn-approve-plan; fn-build-issue-tasks; fn-give-session-own-copy; fn-say-where-code-is; fn-merge-and-clean-up; fn-give-qa-verdict; fn-record-sign-off.
- Out of scope: opening the sessions (fn-follow-work-until-landed); which repository an executor takes (fn-give-session-own-copy); the size and order of the tasks (C4); how a task is built (C5); how a request is merged (C8); what each lens checks (C9); opening a closed issue again on the tracker, which this does not promise.

## Expectation
- What the person sees and enters:
  - On the page of the plan, which repository each part of the work is in; they type yes, or what to change [2].
  - With a build, the repository, `--code api`; then its tasks one by one, or the task it waits for and whose repository that is in [3].
  - On the merge's page and after it, that the issue closes, or that it stays open and for which repository [7].
  - With more work on an issue that landed, the issue, as before; then the copy it goes on in, or that a new copy and branch start from the newest base [6] (A57).
  - With a check, the issue and the repository; the set-up line, when nobody on this machine said yes to it; then the verdict of that repository [5].
  - At the sign-off, their words; the comment before it is posted, with the worst verdict and each repository nobody checked [5].
- When it is refused:
  - Split the work by repository > one names none, where several are set
  - Build a repository's tasks > only waiting tasks are left
  - Start an executor > not set
  - Close the issue > another repository waits
  - Merge > no yes
  - Check it is ready > no approval
  - Check a repository's work > nothing was built there
  - Check a repository's work > the set-up line has no yes
  - Check a repository's work > its set-up failed
  - Record the sign-off > verdict not a pass
- What the product keeps:
  - One plan, in the home; the repository of each task and checkpoint; the repositories the issue needs [2].
  - The commits in each repository; each session's own working files; the tick of each task it ended, in the issue's one task list (A72).
  - The landing of each repository [7]; an earlier landing, and beside it the new commits and request, and the new branch when there is one [6].
  - One QA verdict for each repository of the issue [5]; the sign-off, with the verdict it rests on and the repositories nobody checked [5].
- What it sends:
  - The close of the issue, at the last landing [7].
  - For more work on an issue that landed, a request of its own, to the repository's host [6].
  - Each verdict, as one comment (C9); at the sign-off, one comment on the issue (fn-record-sign-off).
- Rules:

  **One plan, split by repository**
  - A task works in one repository; work in two is two tasks [2].
  - A checkpoint names one repository too [2].
  - With one repository set, a task need not name it [2].
  - The issue's list of repositories is kept from the yes on (A48).
  - A defect needs no plan: its cause names the repository, and one that must be fixed in two gets one executor for each [8]. The first run names the other repository, and a developer starts it there with `--code` (A70).

  **Each session builds its own repository**
  - A task that rests on another repository's open task waits; the session's other tasks go first [3].
  - Two sessions on one issue never write in one file [3], with one exception: the issue's task list, which they tick one at a time, each only its own tasks (A72, Q48).
  - A build that broke off goes on where it stopped, and its half-done files count as its own [9].

  **The issue closes with the last landing**
  - A request says that it closes the issue only when no other repository waits [7]; else it names the issue, where the id means something (A42).
  - Each repository lands by itself; none waits for the other to land (A73).

  **More work on an issue that landed**
  - While the landed copy is still there, the work goes on in it, on its branch; only when it is gone does the work get a new copy, from the newest base (A69, Q49).
  - In both cases the new work gets a request, is reviewed, and lands on a yes of its own [6].
  - The verdict, the yes and the landing of the earlier work count only for that work [6].

  **Each repository is checked**
  - The copy is checked while it is there; else what landed, laid out in a folder of its own [5].
  - That folder goes away after the check [5].
  - The set-up line runs there only after the person's yes to that line, which they were shown [5]; a yes already given on this machine holds (A54).

  **The sign-off rests on the worst verdict**
  - A failed verdict is the worst, then one that is incomplete or missing, then a pass (A66).
  - Each repository nobody checked is named [5].
- Acceptance criteria:

  **One plan, split by repository**
  - Given web-app and api set, when /shape-work plans the work, then each task and each checkpoint names one of them [2]
  - Given a plan with tasks in both, when the person says yes, then the issue needs both [2]
  - Given that plan, when its page is shown, then the person sees the split there and is asked once [2]
  - Given a defect that must be fixed in web-app and api, when it is fixed, then each has an executor of its own, and the issue needs both [8] (A48)
  - Must never: a task names two repositories [2]
  - Must never: one issue gets a plan for each repository [2]

  **Each session builds its own repository**
  - Given a plan with tasks in web-app and api, when /build-work runs with `--code api`, then only api's tasks are built [3]
  - Given web-app's task 3 rests on api's open task 2, when only task 3 is left in web-app, then the session stops and names task 2 and api [3]
  - Given a build that broke off with half-done files in its copy, when it is typed again, then it goes on with that task and those files [9]
  - Must never: a session builds or commits a task of another repository [3]
  - Must never: two sessions on one issue write in one file other than the task list [3] (A72)
  - Must never: a session ticks a task of another repository (A72)

  **The issue closes with the last landing**
  - Given PAY-140 in web-app and api, when web-app lands first, then the issue stays open and the person reads that api has not landed [7]
  - Given api then lands, when its merge ends, then the issue is closed [4] [7]
  - Given api has not landed, when web-app's request opens, then it does not say that it closes the issue [7]
  - Given web-app has landed, when api's request opens, then it says that it closes the issue [7]
  - Must never: an issue is closed while a repository it needs has not landed [4] [7]
  - Must never: a landing leaves out a repository that still waits [7]

  **More work on an issue that landed**
  - Given PAY-123 landed in web-app and its copy is gone, when /fix-work PAY-123 is typed again, then the work starts in a new copy, from the newest base [6]
  - Given the landed copy was kept for a file nobody can make again, when more work starts, then it goes on in that copy (A69, Q49)
  - Given that new work, when it goes up for review, then a new request opens, and the merged one stays as it was [6]
  - Given an approving verdict on the landed work only, when /merge-work is typed, then the new work does not land [6]
  - Must never: new work counts as landed because earlier work of the issue did [6]
  - Must never: the person's yes to the earlier merge lands the new work [6]

  **Each repository is checked**
  - Given a copy that is still there, when checked, then the work in the copy is checked [5]
  - Given a copy that is gone, when checked, then what landed is laid out and checked, and its folder is gone afterwards [5]
  - Given a set-up line nobody allowed, when what landed is to be checked, then the line is shown and does not run before the yes [5]
  - Given PAY-140 in web-app and api, when both are checked, then each has its own verdict [5]
  - Must never: a verdict on web-app is shown as the verdict on api [5]
  - Must never: the check leaves its folder behind [5]

  **The sign-off rests on the worst verdict**
  - Given web-app passed and api failed, when the person signs off, then it rests on the fail [5]
  - Given web-app passed and api was never checked, when the person signs off, then the comment names api as not checked, and it is no pass [5] (A66)
  - Given both passed, when the person signs off, then it rests on a pass [5]
  - Must never: the comment gives the better verdict alone [5]
  - Must never: a repository nobody checked is left out of the comment [5]
- Example: PAY-140, "refund an order": tasks 1 and 2 are in api, task 3 is in web-app. Mia reads that on the plan's page and says yes. Her session in web-app says "Nothing can start: task 3 waits on task 2 of api."; Ravi's session ends task 2, and hers goes on. web-app lands on Monday: "PAY-140 stays open: its work in api has not landed yet." On Wednesday api lands, and PAY-140 closes. Noor types /validate-work PAY-140 --code web-app and reads "pass"; nobody checks api, so when Priya signs PAY-140 off despite that, the comment says "incomplete" and names api. On Friday the refund fails again in web-app: Mia types /fix-work PAY-140, gets a new copy and a new request, and is asked for her yes again.

## Sources
- [1] person: statement-2026-12-28-features-19-to-26.md:12
- [2] person: statement-2026-12-25.md:7
- [3] person: statement-2026-12-25.md:8
- [4] person: statement-2026-12-24-code-apart.md:24-25
- [5] person: statement-2026-12-25.md:13
- [6] person: statement-2026-12-25.md:11
- [7] person: statement-2026-12-25.md:10
- [8] document: design-2026-12-24-code-apart.md:38-40
- [9] person: statement-2026-12-25.md:15

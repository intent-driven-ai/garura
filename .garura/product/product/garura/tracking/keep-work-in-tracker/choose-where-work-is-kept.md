# Feature: Choose where issues and pull requests are kept

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

## Intent
A team says once, in its settings, whether its issues and pull requests live on GitHub, on GitLab, in Jira for the issues alone, or as files in the project, and what each place of Garura's work is called, so nothing guesses the place and every command finds it [1] [2] [3] [4].

## Context
- Who: a team lead, who edits the project's settings of Garura, with no sign-in (A9) [2] [5]; the product, when a command reads the settings, reaches the tracker, writes a local file or asks for an issue's folder, for a developer who types that command (A10) [6] [7] [8] [9] [4].
- Depends on: A9, A10, Q25, Q26.
- Read first: bi-49; the capability's rules; Open issues and keep them up to date; Open, check and merge pull requests; cap-work-outside-home.
- Out of scope: the host the install first writes, how an install changes the settings, and moving work an earlier release left elsewhere (C12); which product the work is on (C1); the run records and the plan in the same issue folder, which are committed (C4, C19); the code itself, which goes to the git remote whatever the tracker [10]; moving approvals once the work has a number.

## Expectation
- What the person sees and enters:
  - In the settings: local, github, gitlab, jira, ado or linear; for GitHub or GitLab, the owner, the name and, for GitLab, the host, in that host's own block [2] [11].
  - In the settings, a place and its new folder [5]. The places are the product model, the screens, the technical design and the issues, each under its part of Garura's folder, and the five folders inside an issue: specs, evidence, checkpoint, context and review [12].
  - With an older file that says "none", a line in each answer of the client that says how to change it [13] [14].
  - On a tracker that is not built yet, one line that names the tracker and the three values that work [15].
  - With a command, an issue's number, with or without its # sign, its key when the issues are in Jira [16], or none [4].
- When it is refused:
  - Choose where work is kept > a tracker it does not know
  - Reach the tracker > a tracker not built yet
  - Rename a place > a place it does not know
  - Rename a place > outside its part
  - Rename a place > two alike
  - Reach the tracker > the host could not say or refused
- What the product keeps:
  - The tracker, the host's details and each renamed place, in the project's settings of Garura [2] [5]; an older settings file is read as it is [6].
  - The issues, on the tracker the settings name (DATA.md, An issue on the tracker) [17].
  - With no tracker, one numbered folder for each issue, made when its number is taken [18].
  - With no tracker, today, three lines under one line that names them, in the repository's own ignore list, which is not shared with a clone: the issue file, the comments file and the pull request file of any issue [19].
- What it sends: on Jira, what a command sends to GitHub or GitLab [17]; nothing while the tracker is not built, because no host is called [7].
- Rules:

  **The tracker of a project**
  - With nothing set, or no settings at all, the work is local [20] [21].
  - The git remote never chooses it [20].
  - The host's address is the one given, else made from the host, the owner and the name; a GitLab owner may be a nested group [11] [22].

  **A settings file from an older Garura**
  - With no tracker set, the tracker an older file names for its issues is used, else the code host it names [6].
  - "none", a value that is gone, is read as local [6] [13].

  **Issues in Jira, ADO or Linear (R67, approved; Jira is built)**
  - R67, approved on 2026-12-21 [23]: every command that reads or writes an issue does so on Jira, ADO or Linear as on GitHub [17]. On ADO and Linear this is not built yet [24].
  - Jira is built: `tracker.issues` names it, an issue is its key, such as PAY-123, and pull requests stay on the git host [3].
  - Nothing is written to Jira before the person saw it and said yes [25].

  **A tracker that is not built yet**
  - The settings accept ado and linear; every call of the client on them stops with the same line [15] [26].

  **The local tracker's files**
  - Not delivered yet: the files of the issues, their comments and the pull requests are committed, or no one else finds them, by the product owner's decision of 2026-12-21, in the words "they need to be comitted, else no one else finds them" [1] [27] [28] (Q25).
  - Not delivered yet: an issue's comments are committed on the branch of the work it belongs to, and a comment alone never makes a merge refuse "the head moved" (Q26).
  - Today the three files stay out of every commit and are the same on every branch, suspected defect D30 [8].
  - Today each line of the ignore list is added once; lines a person wrote stay [19].
  - A folder linked to the repository as a second working copy reads and writes the tracker's files of the main folder [29].
  - Today only these three files are left out; a run record in the same issue's folder still shows as a change [30].

  **The numbers of local issues and pull requests**
  - The next number follows the highest numbered folder, whatever it holds; a folder whose name is not a number is not counted [18].
  - When another run took that number first, the next one is taken [18].
  - The first pull request of issue 12 is number 12; a second, opened after the first merged or closed, takes the next free number, which no issue then holds [9] [31].

  **The names of the places in Garura's folder**
  - The model, screens and design stay under the product part, and the issues under the project part, never that part itself [32].
  - A place inside an issue is one folder name, with no slash and no leading dot [32].
  - A place not named keeps the layout's own [32].
  - Every command, and every file a command names, follows the new name [33].

  **The folder of the issue the work is on**
  - With home and code apart, the home's branch does not name the issue: it is the one typed, else the one the session works on [34].
  - With one folder for both, a branch names its issue as a kind, a slash, the number and a hyphen, such as feature/42-book-a-visit [35].
  - With no issue from any of these, the folder is _unfiled [4].
  - The issue's plan and task list sit in its specs folder [36].
- Acceptance criteria:

  **The tracker of a project**
  - Given no tracker set and a git remote on GitHub, when a command reads the settings, then the work is local [20] (proven by [37] [38])
  - Given gitlab with a host and a nested group, when the settings are read, then the address is made from them [22] (proven by [39])
  - Given "trello", when the settings are read, then it stops and names the allowed values [21] (proven by [40])
  - Must never: the git remote decides where the work is kept [20] (proven by [41])
  - Must never: a tracker Garura does not know is run as a default [21] (proven by [40])

  **A settings file from an older Garura**
  - Given only an older code host of github, when the settings are read, then the work is on GitHub [6] (proven by [42])
  - Given an older code host of github and older issues kept locally, when they are read, then the work is local [6] (proven by [42])
  - Given "none", when a command lists issues, then they are read as local, with the line to run the install [13] (proven by [43])
  - Must never: an older key wins over the tracker set today [6] (proven by [42])
  - Must never: "none" is run as a value of its own [6] (proven by [43])

  **Issues in Jira, ADO or Linear (R67, approved; Jira is built)**
  - Given a project whose settings name Jira, when /fix-work files a defect, then, after the person's yes, the issue is on Jira [17] (proven by [44])
  - R67, approved and not built yet: Given a project on Linear, when /view-work runs, then it shows the open issues of Linear [17] (not proven by a test)
  - Must never: a command names Jira, ADO or Linear in its own steps [45] (proven by [46])
  - Must never: a tracker named in the settings is replaced by another without a word [17] (not proven by a test)

  **A tracker that is not built yet**
  - Given the tracker ado or linear, when a command reads an issue, then it stops with the same line, naming that tracker [15] (proven by [47])
  - Must never: a call of the client reaches a host while the tracker is not built [7] (proven by [47])
  - Must never: a tracker not built is read as local or as a host [7] (proven by [48])

  **The local tracker's files**
  - Today: Given a local pull request, comments on it and on its issue and a second issue, when git is asked what changed, then nothing has [19] (proven by [30])
  - Given a run record written into the issue's evidence, when git is asked what changed, then the record shows [30] (proven by [30])
  - Given a second working copy, when it opens an issue, then the main folder reads it, numbered after the main folder's [29] (proven by [49])
  - Must never: Today: the ignore list gets a line twice [19] (proven by [30])
  - Must never: Today: a comment on a local pull request makes a commit on its branch [8] (proven by [50])
  - Not delivered yet: Given a local issue with its comments and its pull request, when the work is committed, then a teammate's clone holds all three [1] [27] (not proven by a test)
  - Must never: Not delivered yet: an issue of a project with no tracker stays on one machine only [27] (not proven by a test)

  **The numbers of local issues and pull requests**
  - Given issue folder 41 and the folder of work with no issue, when an issue is opened, then it is 42 [18] (proven by [51])
  - Given issue 1 whose pull request merged, when a second is opened from fix/1-again, then it is 2, and there is no issue 2 [31] (proven by [52])
  - Given a second working copy, when it opens an issue, then it takes the next number of the main folder [18] (proven by [49])
  - Must never: two issues share a number [18] (not proven by a test)
  - Must never: a pull request takes a number whose folder already holds one [31] (proven by [52])

  **The names of the places in Garura's folder**
  - Given the design renamed to .garura/product/architecture, when its path is asked for, then it is there [32] (proven by [53])
  - Given evidence renamed to records, when the hidden eval of issue 3 is asked for, then it is in that issue's records folder [32] (proven by [53])
  - Given the settings Garura's source ships, when the places are read, then they are the layout [5] (proven by [54])
  - Must never: a place is read outside its part of Garura's folder [32] (proven by [53])
  - Must never: two places of an issue share one folder [32] (proven by [53])

  **The folder of the issue the work is on**
  - Given no number and a branch with none, when the folder is asked for, then it is the issues folder's _unfiled [4] (proven by [55])
  - Given one folder and branch feature/42-book-a-visit, when the folder is asked for, then it is issue 42's, and its plan is in its specs [35] (proven by [55])
  - Given "#7" typed on that branch, when the folder is asked for, then it is issue 7's [4] (proven by [55])
  - Given home and code apart, a home on the branch feature/42-book-a-visit and a session on PAY-123, when nothing is typed, then it is PAY-123's [34] (not proven by a test)
  - Must never: a number typed loses to the branch's [4] (proven by [55])
  - Must never: work with no issue is written into a numbered issue's folder [4] (proven by [55])
  - Must never: with home and code apart, the home's branch names the issue [34] (not proven by a test)
- Example: a clinic's team with no tracker leaves the setting empty. /shape-work opens issue 1 as a file in the project, and later /fix-work files the next defect after issue 41 as 42. On branch feature/42-book-a-visit, /build-work reads the plan of issue 42 with no number typed. The team calls its design folder architecture, and /design-tech writes the design there. Another team writes linear; /shape-work stops at its first read of the tracker with the one line, and the team sets gitlab. A third keeps its issues in Jira, and /shape-work opens the issue of the work in its Jira project.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-19-to-26.md:7
- [2] code: garura:core/config.yaml:8-25
- [3] code: garura:core/components/commands/_shared/settings.py:120-128
- [4] code: garura:core/components/commands/_shared/places.py:109-117
- [5] code: garura:core/config.yaml:53-69
- [6] code: garura:core/components/commands/_shared/settings.py:139-157
- [7] code: garura:core/components/commands/_shared/tracker.py:217-229
- [8] code: garura:core/components/commands/_shared/local_tracker.py:19-22
- [9] code: garura:core/components/commands/_shared/local_tracker.py:15-17
- [10] code: garura:core/config.yaml:8-17
- [11] code: garura:core/config.yaml:27-32
- [12] code: garura:core/components/commands/_shared/places.py:4-15
- [13] code: garura:core/components/commands/_shared/settings.py:99
- [14] code: garura:core/components/commands/_shared/tracker.py:942-943
- [15] code: garura:core/components/commands/_shared/settings.py:97-117
- [16] document: design-2026-12-24-code-apart.md:8
- [17] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:45
- [18] code: garura:core/components/commands/_shared/local_tracker.py:130-148
- [19] code: garura:core/components/commands/_shared/local_tracker.py:150-167
- [20] code: garura:core/components/commands/_shared/tracker.py:6-20
- [21] code: garura:core/components/commands/_shared/settings.py:147-161
- [22] code: garura:core/components/commands/_shared/tracker.py:177-181
- [23] person: statement-2026-12-21-c21-recs.md:1
- [24] code: garura:core/components/commands/_shared/settings.py:98
- [25] test: garura:core/components/commands/_shared/test_jira_tracker.py:307-312
- [26] code: garura:core/config.yaml:16
- [27] person: statement-2026-12-21-c21.md:2
- [28] document: garura:README.md:127-133
- [29] code: garura:core/components/commands/_shared/local_tracker.py:110-120
- [30] test: garura:core/components/commands/_shared/test_tracker.py:630-639
- [31] code: garura:core/components/commands/_shared/local_tracker.py:338-342
- [32] code: garura:core/components/commands/_shared/settings.py:255-280
- [33] code: garura:core/components/commands/_shared/places.py:209-226
- [34] person: statement-2026-12-24-code-apart.md:27-29
- [35] code: garura:core/components/commands/_shared/places.py:115-117
- [36] code: garura:core/components/commands/_shared/places.py:10-11
- [37] test: garura:core/components/commands/_shared/test_tracker.py:89-91
- [38] test: garura:core/components/commands/_shared/test_tracker.py:557-566
- [39] test: garura:core/components/commands/_shared/test_tracker.py:66-70
- [40] test: garura:core/components/commands/_shared/test_tracker.py:98-101
- [41] test: garura:core/components/commands/_shared/test_tracker.py:113-114
- [42] test: garura:core/components/commands/_shared/test_tracker.py:107-111
- [43] test: garura:core/components/commands/_shared/test_tracker.py:116-123
- [44] test: garura:core/components/commands/_shared/test_issues_elsewhere.py:184-190
- [45] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:33
- [46] test: garura:core/components/commands/_shared/test_issues_elsewhere.py:298-308
- [47] test: garura:core/components/commands/_shared/test_tracker.py:129-135
- [48] test: garura:core/components/commands/_shared/test_tracker.py:93-96
- [49] test: garura:core/components/commands/_shared/test_tracker.py:641-649
- [50] test: garura:core/components/commands/_shared/test_local_flow.py:128-132
- [51] test: garura:core/components/commands/_shared/test_tracker.py:589-592
- [52] test: garura:core/components/commands/_shared/test_tracker.py:717-724
- [53] test: garura:core/components/commands/_shared/test_places.py:61-69
- [54] test: garura:core/components/commands/_shared/test_places.py:55-59
- [55] test: garura:core/components/commands/_shared/test_places.py:71-77

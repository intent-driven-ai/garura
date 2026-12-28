# Feature: Install Garura in a project

Serves: bi-50   ·   Stage: confirmed - 2026-12-28

## Intent
A person lays Garura in a project, with one line run in its folder or with the admin tool from a clone; the install lays every part, tool and setting the version holds, checks that what it laid runs, and keeps one record of it [1] [2] [3] [4] [5].

## Context
- Who: a person at a terminal in the project's folder, who runs the one line; a person who builds Garura, at a terminal in the clone, who runs the admin tool [3]; the product does the rest [6].
- Depends on: A3, A23, A41, Q15.
- Read first: bi-50; the capability's rules; Show the phases and tasks of the issue a session works on; Show all of a project's work in one panel.
- Out of scope: moving a project to a new version and keeping what the person had (Upgrade Garura and keep what the team made); taking Garura out, which uninstall does; Phoenix context itself, which the tool downloads on first need [7]; what a run records to keep; what the panels show and what each guardrail stops.

## Expectation
- What the person sees and enters:
  - With the one line: a version or none, a release tag or main for the newest work; a project name or none, then the folder's name [2] [8]. They see the version, each step, what was laid and the next steps [9].
  - With the admin tool: the project's folder, made when absent; the coding tool, by default the one supported; the clone, when the script is not inside it; whether to write the settings new; where Phoenix context lives and comes from [10]. The project's name is its folder's name [11]. The run ends with how many parts it laid and retired [12].
  - A line for each kind of part laid [6]; for the context tool, whether its settings were kept or written, and the guide [13]; for the tools, "each one loads", or the stop that names the tool [14].
  - From the check: a line for each tier reached; Phoenix context on the machine with its version, or where it will be downloaded; a note when its source does not answer; a warning naming each practice page no tier holds, and its commands [4] [15].
  - "Phoenix context is being prepared in the background, once for each version of it: a few minutes of a small model, about five cents." and how to turn it off in the context tool's settings [16].
  - R44, approved and not built yet: what each way in asks today, and nothing new [17].
  - R39, approved and not built yet: the guardrails laid, and a question before any change to the team's own coding tool settings [18].
  - R80, recommended and approved: a line for the panels, as for each kind of part laid [6].
- When it is refused:
  - Install with one line > the version does not exist
  - Install with one line > no latest release
  - Install with one line > a word it does not know
  - Install with one line > a flag with no value
  - Install from a clone > the other coding tool
  - Install from a clone > the clone is no Garura
  - Check the install > the tool does not run
  - Check the install > a tier is out of reach
  - Check the install > too old a language version
  - Lay the tools > a tool does not load
- What the product keeps:
  - The install record: each part laid with its kind, the retired parts, each tool's folder and the result of the check [5] [19] [20]. The public installer also keeps the installed version, for main with the start of its commit [21] [22]; the admin tool keeps none [23].
  - The settings, named for the project, with the type Project, the tracker setting, and its host's owner, name and address [21] [24]; the context tool's settings [25].
  - The ignore rules in Garura's folder [26], and one that keeps the tools' packages and caches out of the project's history [19].
  - The copy of Phoenix context on the machine, when there is one, brought up to date [27].
  - R44, approved and not built yet: the install record, with the version, from either way in [17] [28].
  - R39, approved and not built yet: the guardrails, on the install record [18].
  - R80, recommended and approved: each panel, in the install record [5].
- What it sends: nothing.
- Rules:

  **With one line**
  - A project that already has Garura's settings is upgraded instead [29].
  - The project's instructions become its instructions file, or go beside the one it has [30].
  - Today the person runs the line or the admin tool themselves; the person decided that an install starts from a prompt in their coding agent [31].

  **From a clone**
  - The clone is found by going up from the script to the folder that holds Garura's parts and settings [32].
  - There is one set of parts, every command, skill and agent [33] (proven by [34]).

  **One engine behind both ways in**
  - R44, approved and not built yet: One engine does every install; the one line and the admin tool are two ways into it [17].
  - R44, approved and not built yet: Both ways keep the install record with the version, and both take out what the version dropped [17] [28].
  - R44: Today only the one line writes the version, and only the admin tool takes out what the version dropped [28].

  **Commands, skills and agents**
  - A command is laid like a skill, with its intent file and scripts, and keeps its own model; a skill keeps none, so it runs on its user's; an agent keeps its own [6] (proven by [35] [36]).
  - The files they share are laid in one shared folder [6].
  - A part whose page says deprecated or stale is not laid; the admin tool takes out one that became stale [37] (proven by [38] [39]).
  - A folder with no page, or named from a dot or an underscore, is skipped [40].

  **Where issues live**
  - A remote on GitHub names GitHub; any other host is GitLab, with the group path as the owner and a host of its own written down [24] [41] (proven by [42] [43]).
  - With no remote, issues and pull requests are files in the project, and the setting says how to switch later [44] (proven by [45]).
  - A remote that cannot be read counts as none [41].
  - Only settings written new are filled this way [46].

  **The context tool and its guide**
  - A re-install replaces the tool whole and keeps settings a person edited; an older default place or address becomes today's [47] (proven by [48] [49]).
  - The new copy is made whole before it replaces the old one [50] (proven by [51]).
  - The memory tool and guide of an older install are removed when its record lists them; a rules file a person wrote under that name stays, but see D18 [52] (proven by [53] [54]).
  - Nothing is laid on the machine, and a folder an older install laid there stays, unread [55] (proven by [56]).

  **The other tools**
  - A tool's packages come with the version when it has them, else they are fetched [57] (proven by [58] [59]).
  - A tool the rewrite removed, its tests and its caches are never laid [60] (proven by [61] [62]).
  - A re-install replaces each tool whole and takes out one that left the version [19] (proven by [63]).
  - The admin tool writes its record before it stops; the public installer stops at once, see D19 [64] [65] (proven by [66]).

  **The check at the end**
  - A failed check ends the install as failed, after the record and the version are written [67] [68] (proven by [69] [70]).
  - Phoenix context not on the machine yet is reported, never a failure [4] (proven by [71]).
  - A missing practice page is a warning: the install goes on, and a command that needs it stops [15] (proven by [72]).

  **The install record**
  - The record names the kind of each part, because commands and skills share one folder [5].
  - A part the person had is noted in the record at once, so an install that stops part way still gives it back [73].
  - The public installer keeps on the record a part an earlier install laid that is still in the project [74].
  - Only the public installer writes the installed version; the admin tool's record holds none [22] [23].
  - A review leaves out a file only when the record lists it, and never the project's own files [75] (proven by [76]).

  **A run's own files**
  - Ignored: each issue's status and its older names, caches, each command's working folder, the agents' briefs, and a run's decisions with their lines [77].
  - The questions and answers and the lessons of an issue are kept [78] (proven by [79]).
  - Each install writes the rules again, so an older install gains the new folders [80] (proven by [81]).
  - A command that gains a working folder is added to the list [78] (proven by [82]).

  **Phoenix context on the machine**
  - Nothing is downloaded when no copy is on the machine [83] (proven by [84]).
  - A copy that cannot be brought up to date is left as it is, and the check goes on [27].
  - The admin tool's own words say the install never writes to Phoenix context's place; the code brings a copy there up to date (Q15) [85] [27].
  - It does not start when Phoenix context is not on the machine, when the check failed, or when a person turned it off [16] (proven by [86]).
  - Nothing needs it: a run works without it [16].

  **Guardrails**
  - R39, approved and not built yet: Every install lays the guardrails, in every project [18].
  - R39, approved and not built yet: The install changes the team's own coding tool settings only on the person's yes [18]. One exception: where code repositories are set, it adds the line fn-give-session-own-copy names, and says so [87] (A41).

  **The two side panels (R80, recommended and approved)**
  - R80, recommended and approved: The panels are laid beside the commands, and Garura's commands do not know they exist [88] [89].
  - R80, recommended and approved: A panel is laid, laid again by an upgrade and taken out by an uninstall like any other part on the record; a project whose coding tool cannot show them gets none [5] [90] [91] [88].
  - R80, recommended and approved: The way of running a project's work is laid with the orchestrator panel, so it holds in every project from the first day [92].
  - R80, recommended and approved: An uninstall leaves the orchestrator's list and notes, which stand outside the project [93] [90].
  - R80: Today the install lays both panels, and none for a coding tool that cannot show them [89] (proven by [94]).
- Acceptance criteria:

  **With one line**
  - Given an empty project, when the person runs the line with main, then the commands and the context tool are laid and the version reads main with its commit [21] (proven by [84])
  - Given a project with no instructions file, when Garura is installed, then the project gets Garura's instructions [30] (proven by [95])
  - Must never: a version that does not exist installs the newest work instead [8] [96] (not proven by a test)
  - Must never: the admin tools are laid in the project [97] (proven by [84])

  **From a clone**
  - Given a clone, when the person installs into a new folder, then the folder is made and each command is laid with its intent file and scripts [10] (proven by [35])
  - Given the other coding tool, when the person installs, then the run stops and no folder is made [98] (proven by [99])
  - Must never: an install for the other coding tool changes the project [98] (proven by [100])
  - Must never: a smaller set of parts is laid [33] (proven by [34])

  **One engine behind both ways in**
  - R44, approved and not built yet: Given the same version, when a project is installed with the one line and another with the admin tool, then both get the same parts and the same record [17] (not proven by a test)
  - R44, approved and not built yet: Given an install from a clone, when it ends, then the record holds the version [28] (not proven by a test)
  - R44, approved and not built yet: Given a part the last record lists that the version dropped, when the one line upgrades the project, then the part is taken out [17] [28] (not proven by a test)
  - Must never: R44, approved and not built yet: the two ways lay different parts from the same version [17] (not proven by a test)
  - Must never: R44, approved and not built yet: an install ends with no version on its record [28] (not proven by a test)

  **Commands, skills and agents**
  - Given a command of the version, when Garura is installed, then its page, intent file and scripts are laid together [6] (proven by [35])
  - Given a command marked stale, when Garura is installed, then it is not laid [37] (proven by [38])
  - Given a part that became stale, when the admin tool installs again, then it is taken out [37] (proven by [39])
  - Must never: the install or uninstall admin tool is laid [101] (proven by [102])
  - Must never: a skill keeps a model of its own [6] (proven by [36])

  **Where issues live**
  - Given a GitHub remote, when the settings are written new, then they name GitHub with its owner and name [24] (proven by [42])
  - Given a GitLab remote in a nested group, when they are written new, then they name GitLab with the group path [24] (proven by [43])
  - Given no remote, when they are written new, then they name files in the project and how to switch [44] (proven by [45])
  - Must never: the tracker of settings that are there already is filled from the remote [46] (not proven by a test)
  - Must never: a remote that cannot be read stops the install [41] (not proven by a test)

  **The context tool and its guide**
  - Given a project, when Garura is installed, then the tool, its settings and the guide are laid [25] (proven by [103])
  - Given settings a person edited, when Garura is installed again, then their values stay [47] (proven by [48] [104])
  - Given a re-install that stops part way, when it stops, then the old tool and settings are where they were [50] (proven by [51])
  - Must never: a practice page is written on the machine [55] (proven by [56])
  - Must never: the admin tool removes a rules file no earlier record lists [52] (proven by [54])

  **The other tools**
  - Given a tool without its packages, when Garura is installed, then it gets them and loads [57] (proven by [58])
  - Given a tool that does not load, when Garura is installed, then the install stops and names it [14] (proven by [105])
  - Given a tool that left the version, when Garura is installed again, then it is taken out [19] (proven by [63])
  - Must never: a tool the rewrite removed is laid [60] (proven by [61])
  - Must never: a tool's tests are laid [60] (proven by [62])

  **The check at the end**
  - Given no short-term folder, when the install checks, then it fails naming short-term context [4] (proven by [106])
  - Given a context tool that cannot run, when the install checks, then it fails [4] (proven by [107])
  - Given Phoenix context's source not answering, when the install checks, then it notes it and does not fail [4] (proven by [71])
  - Must never: a failed check leaves no install record [67] (proven by [69])
  - Must never: a missing practice page fails the install [15] (proven by [72])

  **The install record**
  - Given a public install of main, when it ends, then the version reads main with its commit [22] (proven by [84])
  - Given a record that lists a skill, a tool and the guide, when a file is looked up, then each counts as Garura's [75] (proven by [76])
  - Given an update that took a part away, when the earlier commit's record is read, then the part still counts as Garura's [75] (proven by [108])
  - Must never: the project's instructions or settings count as Garura's install [75] (proven by [76])
  - Must never: a record entry outside Garura's folders hides the product's code [75] (proven by [109])

  **A run's own files**
  - Given an install, when it ends, then each working folder is ignored and the questions and lessons are not [77] (proven by [79])
  - Given an older ignore file, when Garura is upgraded, then it is written again whole [80] (proven by [81])
  - Must never: the questions and answers of an issue are ignored [78] (proven by [79])
  - Must never: a working folder a command names is missing from the list [78] (proven by [82])

  **Phoenix context on the machine**
  - Given an older copy on the machine, when Garura is installed, then it is brought up to its source before the pages are checked [27] (not proven by a test)
  - Given no copy, when Garura is installed, then none is downloaded [83] (proven by [84])
  - Given Phoenix context on the machine and nothing turned off, when Garura is installed, then preparing starts and the line says so [16] (proven by [86])
  - Given it turned off, when Garura is installed, then nothing starts [16] (proven by [86])
  - Must never: the install lays a practice page of its own on the machine [7] (proven by [84])
  - Must never: the check fails because the copy could not be brought up to date [27] (not proven by a test)
  - Must never: the install waits for it to finish [16] (not proven by a test)
  - Must never: it starts after a failed check [16] (proven by [86])

  **Guardrails**
  - R39, approved and not built yet: Given a project, when Garura is installed, then the guardrails are laid and the record lists them [18] (not proven by a test)
  - R39, approved and not built yet: Given the person says no to a change of their coding tool settings, when the install ends, then those settings are as they were [18] (not proven by a test)
  - Must never: R39, approved and not built yet: the team's own coding tool settings change with no yes, but for that one line [18] [87] (not proven by a test)

  **The two side panels (R80, recommended and approved)**
  - R80, recommended and approved: Given a project whose coding tool can show the panels, when Garura is installed, then both commands can be typed there [88] [89] (not proven by a test)
  - R80, recommended and approved: Given a project with a Garura from before the panels, when it is upgraded, then both panels are there [91] (not proven by a test)
  - R80, recommended and approved: Given both panels on the record, when Garura is uninstalled, then both are gone [90] (not proven by a test)
  - Must never: R80, recommended and approved: a command is changed so that a panel works [88] [110] [111] (not proven by a test)
  - Must never: R80, recommended and approved: an install opens a panel [112] [89] (not proven by a test)
- Example: Priya runs the line in her shop's folder with main. The shop's remote is on GitHub under its team, so the new settings name GitHub, that team and the shop. The linter's packages are missing from the download; the install fetches them and loads the linter. Both tiers are reached, a note says Phoenix context's source does not answer, and it ends "Garura main@01234567 initialized successfully!".

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:11
- [2] code: garura:installer/install.sh:40-68
- [3] code: garura:core/components/plays/install-garura/SKILL.md:9-17
- [4] code: garura:core/components/plays/install-garura/SKILL.md:116-120
- [5] code: garura:core/components/plays/install-garura/SKILL.md:72-75
- [6] code: garura:core/components/plays/install-garura/SKILL.md:37-45
- [7] code: garura:core/components/plays/install-garura/SKILL.md:113-115
- [8] document: garura:README.md:196-198
- [9] code: garura:installer/install.sh:516-534
- [10] code: garura:core/components/plays/install-garura/SKILL.md:143-158
- [11] code: garura:core/components/plays/install-garura/scripts/install.py:312
- [12] code: garura:core/components/plays/install-garura/scripts/install.py:507-508
- [13] code: garura:core/components/plays/install-garura/scripts/context_system.py:245-262
- [14] code: garura:core/components/plays/install-garura/scripts/tools_system.py:186-197
- [15] code: garura:core/components/plays/install-garura/SKILL.md:121-124
- [16] code: garura:core/components/plays/install-garura/scripts/context_system.py:305-319
- [17] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:9
- [18] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:30
- [19] code: garura:core/components/plays/install-garura/scripts/tools_system.py:25-29
- [20] code: garura:core/components/plays/install-garura/scripts/install.py:353
- [21] code: garura:installer/install.sh:92-100
- [22] code: garura:installer/install.sh:510-513
- [23] code: garura:core/components/plays/install-garura/scripts/install.py:449-456
- [24] code: garura:core/components/plays/install-garura/scripts/install.py:171-204
- [25] code: garura:core/components/plays/install-garura/SKILL.md:89-99
- [26] code: garura:core/components/plays/install-garura/SKILL.md:60-61
- [27] code: garura:core/components/plays/install-garura/scripts/context_system.py:337-342
- [28] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:35
- [29] code: garura:installer/install.sh:72-77
- [30] code: garura:installer/install.sh:217-252
- [31] person: statement-2026-12-17-c12.md:1
- [32] code: garura:core/components/plays/install-garura/scripts/install.py:115-140
- [33] code: garura:core/components/plays/install-garura/SKILL.md:160-161
- [34] test: garura:core/components/plays/install-garura/scripts/test_install.py:467-473
- [35] test: garura:core/components/plays/install-garura/scripts/test_install.py:426-439
- [36] test: garura:core/components/plays/install-garura/scripts/test_install.py:440-449
- [37] code: garura:installer/install.sh:396-398
- [38] test: garura:core/components/plays/install-garura/scripts/test_install.py:1324-1334
- [39] test: garura:core/components/plays/install-garura/scripts/test_install.py:1371-1383
- [40] code: garura:core/components/plays/install-garura/SKILL.md:127-128
- [41] code: garura:core/components/plays/install-garura/scripts/install.py:145-163
- [42] test: garura:core/components/plays/install-garura/scripts/test_install.py:2034-2041
- [43] test: garura:core/components/plays/install-garura/scripts/test_install.py:2042-2048
- [44] code: garura:core/components/plays/install-garura/scripts/install.py:166-168
- [45] test: garura:core/components/plays/install-garura/scripts/test_install.py:2049-2057
- [46] code: garura:core/components/plays/install-garura/scripts/install.py:315-319
- [47] code: garura:core/components/plays/install-garura/SKILL.md:98-104
- [48] test: garura:core/components/plays/install-garura/scripts/test_install.py:723-734
- [49] test: garura:core/components/plays/install-garura/scripts/test_install.py:932-955
- [50] code: garura:core/components/plays/install-garura/scripts/context_system.py:218-233
- [51] test: garura:core/components/plays/install-garura/scripts/test_install.py:735-747
- [52] code: garura:core/components/plays/install-garura/scripts/context_system.py:180-203
- [53] test: garura:core/components/plays/install-garura/scripts/test_install.py:761-772
- [54] test: garura:core/components/plays/install-garura/scripts/test_install.py:773-777
- [55] code: garura:core/components/plays/install-garura/SKILL.md:126-128
- [56] test: garura:core/components/plays/install-garura/scripts/test_install.py:621-634
- [57] code: garura:core/components/plays/install-garura/scripts/tools_system.py:17-23
- [58] test: garura:core/components/plays/install-garura/scripts/test_install.py:1657-1668
- [59] test: garura:core/components/plays/install-garura/scripts/test_install.py:1674-1682
- [60] code: garura:core/components/plays/install-garura/scripts/tools_system.py:11-15
- [61] test: garura:core/components/plays/install-garura/scripts/test_install.py:1746-1767
- [62] test: garura:core/components/plays/install-garura/scripts/test_install.py:1548-1559
- [63] test: garura:core/components/plays/install-garura/scripts/test_install.py:1560-1582
- [64] code: garura:core/components/plays/install-garura/scripts/install.py:499-502
- [65] code: garura:installer/install.sh:355-362
- [66] test: garura:core/components/plays/install-garura/scripts/test_install.py:1725-1737
- [67] code: garura:core/components/plays/install-garura/scripts/install.py:494-506
- [68] code: garura:installer/install.sh:385-392
- [69] test: garura:core/components/plays/install-garura/scripts/test_install.py:894-908
- [70] test: garura:core/components/plays/install-garura/scripts/test_install.py:1886-1896
- [71] test: garura:core/components/plays/install-garura/scripts/test_install.py:848-853
- [72] test: garura:core/components/plays/install-garura/scripts/test_install.py:858-876
- [73] code: garura:core/components/plays/install-garura/scripts/persons_files.py:163-166
- [74] code: garura:core/components/plays/install-garura/scripts/persons_files.py:172
- [75] code: garura:core/components/commands/_shared/garura_install.py:2-12
- [76] test: garura:core/components/commands/_shared/test_garura_install.py:33-41
- [77] code: garura:core/components/plays/install-garura/scripts/install.py:228-251
- [78] code: garura:core/components/plays/install-garura/scripts/install.py:207-214
- [79] test: garura:core/components/plays/install-garura/scripts/test_install.py:1425-1451
- [80] code: garura:installer/install.sh:364-368
- [81] test: garura:core/components/plays/install-garura/scripts/test_install.py:1857-1874
- [82] test: garura:core/components/plays/install-garura/scripts/test_install.py:1463-1474
- [83] code: garura:core/components/plays/install-garura/scripts/context_system.py:299
- [84] test: garura:core/components/plays/install-garura/scripts/test_install.py:1827-1841
- [85] code: garura:core/components/plays/install-garura/SKILL.md:191-192
- [86] test: garura:core/components/plays/install-garura/scripts/test_install.py:593-600
- [87] document: design-2026-12-24-code-apart.md:75-77
- [88] document: view-executor-definition-and-design.md:286-287
- [89] code: garura:core/components/plays/install-garura/scripts/adapters/claude.py:124-138
- [90] code: garura:core/components/plays/uninstall-garura/SKILL.md:20-25
- [91] code: garura:core/components/plays/install-garura/SKILL.md:163
- [92] person: statement-2026-12-24-review.md:1
- [93] document: view-executor-definition-and-design.md:533-534
- [94] test: garura:core/components/plays/install-garura/scripts/test_install.py:1348-1361
- [95] test: garura:core/components/plays/install-garura/scripts/test_install.py:1923-1926
- [96] code: garura:installer/install.sh:107-111
- [97] code: garura:installer/install.sh:470-471
- [98] code: garura:core/components/plays/install-garura/scripts/install.py:87-98
- [99] test: garura:core/components/plays/install-garura/scripts/test_install.py:717-722
- [100] test: garura:core/components/plays/install-garura/scripts/test_install.py:704-716
- [101] code: garura:core/components/plays/install-garura/SKILL.md:53
- [102] test: garura:core/components/plays/install-garura/scripts/test_install.py:450-456
- [103] test: garura:core/components/plays/install-garura/scripts/test_install.py:637-661
- [104] test: garura:core/components/plays/install-garura/scripts/test_install.py:1967-1979
- [105] test: garura:core/components/plays/install-garura/scripts/test_install.py:1710-1724
- [106] test: garura:core/components/plays/install-garura/scripts/test_install.py:809-815
- [107] test: garura:core/components/plays/install-garura/scripts/test_install.py:816-823
- [108] test: garura:core/components/commands/_shared/test_garura_install.py:47-54
- [109] test: garura:core/components/commands/_shared/test_garura_install.py:42-46
- [110] document: view-executor-definition-and-design.md:27
- [111] person: statement-2026-12-24-panels.md:1
- [112] document: view-executor-definition-and-design.md:25

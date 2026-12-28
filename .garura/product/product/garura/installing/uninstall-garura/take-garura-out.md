# Feature: Take Garura out and keep the team's work

Serves: bi-50   ·   Stage: confirmed - 2026-12-28

## Intent
A person takes Garura out of a project: exactly what the install record names goes, what the person had where a part was laid comes back, and every piece of the team's work stays [1] [2] [3] [4].

## Context
- Who: a person of a team leaving Garura, at a terminal in a clone of Garura, naming the project's folder [5] [6]. For what is approved and not built: a person of a team that installed with the one line, in the project's folder [7].
- Depends on: A3, A4, Q17.
- Read first: bi-50; the capability's rules; Install Garura in a project; Upgrade Garura and keep what the team made.
- Out of scope: the project's own instructions file, which the install never moves; an install whose record was never written, which uninstall cannot see (D19).

## Expectation
- What the person sees and enters:
  - The project's folder; the run ends with "done — removed <n> item(s)" [8] [9].
  - "put back your own <part>" for each part of their own, or "would put back" in a dry run [10].
  - With the dry run: each part that would go, each part that would be put back, and "done — would remove <n> item(s) (dry run)" [11] [9].
  - With the purge, which the admin tool uses only when the person clearly wants the settings gone, and confirms first [12]: "purged host config <path>" for each setting removed [13].
  - For the pages an older install laid on the machine, "left <folder> as it is: an older install laid it, and Garura no longer uses it" [14].
  - Not delivered yet: seeing the list of what goes and what stays, and saying yes to it, before anything is removed (R47); and taking Garura out with the one line that installs it, with no clone of Garura (R48) [1].
  - R47, approved and not built yet: the list of what goes and the list of what stays, the team's work, its product model and its own files among what stays; then their yes or no [15].
  - R48, approved and not built yet: the one line, asked to take Garura out, in the project's folder; then what the uninstall shows today [7].
- When it is refused:
  - Uninstall > the folder is not there
  - Uninstall > the record cannot be read
  - Uninstall > there is no record
  - Take out the context tool and its guide > the instructions file holds no block of Garura's
  - Put back what the person had > something else is in its place
  - Put back what the person had > its place is outside the project
  - Leave what the team made > a folder still holds work
  - Show what would go > the folder is not there
  - Show what would go > the record cannot be read
  - Show what would go > there is no record
  - Purge the coding tool's settings > the purge was not asked
- What the product keeps:
  - Short-term context, the project's context, the product model, the parts moved aside, Phoenix context's copy on the machine and the pages an older install laid there, all as they were [4] [16] [17].
  - Nothing of Garura's own: the context tool's settings go with the tool [18], and the install record is removed last [19]; after a dry run it stays [11].
- What it sends: nothing.
- Rules:

  **What the record names**
  - What goes, when the record names it: commands, skills, agents, shared files, Garura's settings, its instructions written beside the project's own, the installed version, the ignore rules, each tool and the tools' ignore file [2] [20] [21].
  - A public install's record is reversed the same way [22] (proven by [23]).

  **The context tool and its guide**
  - The tool's folder goes, and with it a half copy a re-install that stopped part way left beside it [24] (proven by [25]).
  - The guide goes as a file when the install laid it as one; when the install wrote it as a marked block into the project's own instructions file, only the block goes and the rest stays [18] [26] (proven by [27]).
  - A file that holds nothing once the block is out is removed [26].

  **What the install kept beside**
  - A kept skill's page gets its own name back, so the coding tool loads it again [28] (proven by [29]).
  - A part kept under an old name of Garura's goes back under that name [30].
  - A part the person had where a later install retired Garura's is already back, and stays as it is [31].
  - Only what the record lists as kept goes back [10].

  **The team's work**
  - What stays in the project: each issue's notes, plans and evidence; the project's context; the product model and Garura's folder around them [4] [32].
  - What stays on the machine: Phoenix context, which other projects use, and the pages an older install laid, also with the purge [16] [14].
  - A folder goes only when it is empty once the removal is done [32].

  **Seeing first what would go**
  - The admin tool uses the dry run to show the person the reach of the removal first, and prefers it when unsure [11] [33].
  - The count of a dry run is the count the removal would give [9].

  **The coding tool's machine-wide settings**
  - Only the settings files the record names go, by their exact place [13].
  - An install for the coding tool supported today writes no machine-wide settings, so its record names none and the purge removes nothing more [34] [35].
  - The tool's own words say the purge also removes the shared context, or the issue folders; it removes neither (Q17) [36] [14] [37].

  **A record an older install wrote**
  - A first-form record names skills, plays, commands and agents by name; each is taken out of the coding tool's folders, with Garura's instructions written beside the project's own [38].
  - A first-form record's names are not checked to stay inside the project, so a name that climbs out of the coding tool's folder is followed: suspected defect D20 [38] [39].
  - A record from before context was called context names the memory tool and the memory guide, and both go; the older guide's block in a shared instructions file goes too [40] [41] (proven by [42] [43]).
  - The folder where an earlier install laid the tool goes when it is empty [44].

  **What goes and what stays, and a yes**
  - R47, approved and not built yet: Nothing in the project changes before the person's yes [15].
  - R47, approved and not built yet: On a yes the uninstall removes exactly what the record names, and keeps the team's work, its product model and its own files [15].
  - R47: Today the uninstall removes without asking, and the list comes only from a separate dry run [45].

  **Through the one line**
  - R48, approved and not built yet: Both ways in can take Garura out again; the one line needs no copy of Garura's source [7].
  - R48, approved and not built yet: Taken out through the one line, Garura removes the same parts the uninstall from a clone removes [7].
  - R48: Today only the admin tool, run from a clone, takes Garura out (A4).
- Acceptance criteria:

  **What the record names**
  - Given an install, when the person uninstalls, then each command, the tools and Garura's empty folders are gone [2] (proven by [46])
  - Given a tool a re-install recorded, when the person uninstalls, then the tool and the tools' ignore file are gone [20] (proven by [47])
  - Given no install record, when the person uninstalls, then nothing changes and the run says there is nothing to do [8] (not proven by a test)
  - Must never: a file or folder outside the project's folder is removed, even when the record names it [48] (proven by [49])
  - Must never: the project's own instructions file is removed [21] (proven by [23])

  **The context tool and its guide**
  - Given an install, when the person uninstalls, then the context tool and the guide are gone [18] (proven by [46])
  - Given a stopped re-install's half copy of the tool, when the person uninstalls, then it is gone too [24] (proven by [25])
  - Given the project's own instructions file with Garura's block in it, when the person uninstalls, then the file reads as it did before the block [26] (proven by [27])
  - Must never: a line of the project's own instructions outside Garura's block is changed [26] (proven by [27])
  - Must never: the tool is left behind when the install recorded it [24] (proven by [46])

  **What the install kept beside**
  - Given the person's agent, skill, shared page and ignore file, when Garura is installed twice and uninstalled, then each is as they left it, with no kept copy [3] (proven by [29])
  - Given a skill of the person's under an old Garura name, when Garura is uninstalled, then it reads as before [10] [28] (proven by [30])
  - Given a public install over the person's agent and skill, when Garura is uninstalled, then each is in its place [50] (proven by [23])
  - Must never: something standing in the part's place by now is replaced by the kept part [10] (not proven by a test)
  - Must never: a kept part is moved to a place outside the project [10] [48] (not proven by a test)

  **The team's work**
  - Given a plan in an issue's folder, when the person uninstalls, then the plan is still there [4] (proven by [51])
  - Given a page in the project's context, when the person uninstalls, then it is still there [4] (proven by [52])
  - Given an older install's pages on the machine, when the person uninstalls with or without the purge, then each page reads as before [14] (proven by [53] [54])
  - Must never: a file of the team's work is removed [4] (proven by [51] [52])
  - Must never: Phoenix context or an older install's pages on the machine are removed [16] (proven by [54])

  **Seeing first what would go**
  - Given an install with a part the person had kept beside, when the person runs the dry run, then the kept part is still beside [11] (proven by [55])
  - Given an install, when the person runs the dry run, then the context tool and its guide are still in place [11] (proven by [56])
  - Must never: a dry run removes, moves or writes a file [11] (proven by [55] [56])
  - Must never: a dry run removes the install record [11] (not proven by a test)

  **The coding tool's machine-wide settings**
  - Given a record that names machine-wide settings, when the person uninstalls without the purge, then each stays and the run names it [13] (not proven by a test)
  - Given that record, when the person uninstalls with the purge, then each named setting is gone [13] (not proven by a test)
  - Given an older install's pages on the machine, when the person uninstalls with the purge, then they stay [14] (proven by [53])
  - Must never: the purge removes the team's work or any context [14] [37] (proven by [53])
  - Must never: a machine-wide setting goes without the purge [13] (not proven by a test)

  **A record an older install wrote**
  - Given a record that names the memory tool and the memory guide, when the person uninstalls, then both are gone [40] (proven by [42])
  - Given a shared instructions file with the older guide's block, when the block is taken out, then only the project's own lines stay [41] (proven by [43])
  - Must never: an older install's pages on the machine are removed, also with the purge [40] (proven by [42])
  - Must never: the project's own instructions file is removed for a first-form record [38] (not proven by a test)

  **What goes and what stays, and a yes**
  - R47, approved and not built yet: Given an install, when an uninstall starts, then the person sees what goes and what stays before anything changes [15] (not proven by a test)
  - R47, approved and not built yet: Given the person says no, when the uninstall ends, then the project is as it was [15] (not proven by a test)
  - R47, approved and not built yet: Given the person says yes, when the uninstall ends, then nothing the record names is left and the team's work, product model and own files are where they were [15] (not proven by a test)
  - Must never: R47, approved and not built yet: an uninstall removes a file before the person's yes [15] (not proven by a test)
  - Must never: R47, approved and not built yet: an uninstall removes a file the record does not name [15] (not proven by a test)

  **Through the one line**
  - R48, approved and not built yet: Given a project installed with the one line and no copy of Garura's source on the machine, when the person takes Garura out through the one line, then nothing the install record names is left [7] (not proven by a test)
  - R48, approved and not built yet: Given the same project, when it is taken out through the one line or from a clone, then the same parts go and the same parts stay [7] (not proven by a test)
  - Must never: R48, approved and not built yet: taking Garura out through the one line removes a file the record does not name [7] (not proven by a test)
- Example: Ana runs the dry run on the shop's project, reads the list and the count, and finds the project exactly as it was. She uninstalls: the commands, the context tool and the empty folders go, the run counts them, her own code-builder agent is back in its place, and the issue folders with the plans and the product model stay. The machine-wide settings of another coding tool stay too, and the run says how to remove them.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:12
- [2] code: garura:core/components/plays/uninstall-garura/SKILL.md:41-60
- [3] code: garura:core/components/plays/uninstall-garura/SKILL.md:37-39
- [4] code: garura:core/components/plays/uninstall-garura/SKILL.md:30-35
- [5] code: garura:core/components/plays/uninstall-garura/SKILL.md:9-12
- [6] code: garura:core/components/plays/uninstall-garura/SKILL.md:70-71
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:21
- [8] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:136-140
- [9] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:250-253
- [10] code: garura:core/components/plays/install-garura/scripts/persons_files.py:131-147
- [11] code: garura:core/components/plays/uninstall-garura/SKILL.md:82-84
- [12] code: garura:core/components/plays/uninstall-garura/SKILL.md:72-73
- [13] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:170-177
- [14] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:202-206
- [15] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:32
- [16] code: garura:core/components/plays/uninstall-garura/SKILL.md:62-66
- [17] document: garura:README.md:228
- [18] code: garura:core/components/plays/uninstall-garura/SKILL.md:51-54
- [19] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:211-212
- [20] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:187-201
- [21] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:167-169
- [22] code: garura:core/components/plays/install-garura/scripts/persons_files.py:177-183
- [23] test: garura:core/components/plays/install-garura/scripts/test_install.py:1898-1921
- [24] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:123-133
- [25] test: garura:core/components/plays/install-garura/scripts/test_install.py:1190-1194
- [26] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:95-120
- [27] test: garura:core/components/plays/install-garura/scripts/test_install.py:1152-1160
- [28] code: garura:core/components/plays/install-garura/scripts/persons_files.py:63-67
- [29] test: garura:core/components/plays/install-garura/scripts/test_install.py:1014-1031
- [30] test: garura:core/components/plays/install-garura/scripts/test_install.py:1069-1076
- [31] test: garura:core/components/plays/install-garura/scripts/test_install.py:1052-1059
- [32] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:214-231
- [33] code: garura:core/components/plays/uninstall-garura/SKILL.md:108
- [34] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/plays/install-garura/scripts/adapters/claude.py:132-134
- [35] code: garura:core/components/plays/install-garura/scripts/persons_files.py:178
- [36] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:239-240
- [37] code: garura:core/components/plays/uninstall-garura/SKILL.md:3
- [38] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:178-185
- [39] code: garura:core/components/plays/uninstall-garura/SKILL.md:38-39
- [40] code: garura:core/components/plays/uninstall-garura/SKILL.md:27-28
- [41] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:85-92
- [42] test: garura:core/components/plays/install-garura/scripts/test_install.py:1206-1217
- [43] test: garura:core/components/plays/install-garura/scripts/test_install.py:1162-1167
- [44] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:225
- [45] code: garura:core/components/plays/uninstall-garura/SKILL.md:79-84
- [46] test: garura:core/components/plays/install-garura/scripts/test_install.py:1146-1150
- [47] test: garura:core/components/plays/install-garura/scripts/test_install.py:1560-1582
- [48] code: garura:core/components/plays/install-garura/scripts/persons_files.py:56-60
- [49] test: garura:core/components/plays/install-garura/scripts/test_install.py:1092-1104
- [50] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:208-209
- [51] test: garura:core/components/plays/install-garura/scripts/test_install.py:1169-1175
- [52] test: garura:core/components/plays/install-garura/scripts/test_install.py:1177-1181
- [53] test: garura:core/components/plays/install-garura/scripts/test_install.py:1078-1090
- [54] test: garura:core/components/plays/install-garura/scripts/test_install.py:1196-1204
- [55] test: garura:core/components/plays/install-garura/scripts/test_install.py:1033-1037
- [56] test: garura:core/components/plays/install-garura/scripts/test_install.py:1183-1188

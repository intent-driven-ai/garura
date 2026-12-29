# Feature: Upgrade Garura and keep what the team made

Serves: bi-50   ·   Stage: confirmed - 2026-12-28

## Intent
A project moves to a new version of Garura, and everything the team made stays: its own instructions, agents and skills, every setting a person wrote, and its earlier work; only what an earlier install laid is replaced, taken out or moved aside [1] [2] [3] [4] [5].

## Context
- Who: the person who upgrades, with the one line or from a clone [4] [6]; the product does the rest [2].
- Depends on: A3, Q56.
- Read first: bi-50; the capability's rules; Install Garura in a project.
- Out of scope: how the notes of a release are written; the person's own parts, which Garura never laid and never changes; what the model says about the product, which only its author changes; any value of the settings a person set.

## Expectation
- What the person sees and enters:
  - For each part of their own that is kept, "KEPT YOURS: <part> was there already. It is now <part>.before-garura, and uninstall puts it back." [7]
  - "config: kept yours, and added with their defaults: <names>", or "config: kept existing" [8]. With the admin tool they may ask for the settings to be written new [9].
  - With the admin tool, "retired: <part> (placed by a previous install, no longer in source)", or "(old name; now <part>)" [4] [10].
  - "MOVED AWAY: <n> skills and agents of the Garura that was here before. They are in <folder>/, unchanged; delete that folder when you miss nothing." [11]
  - For earlier work, each place moved, and each place left with why [5].
  - R40, approved and not built yet: the version before and after, the notes of each release between them, the list of what changes in this project; then their yes or no [12].
  - R42, approved and not built yet: each part they changed, with the change; then their yes or no for each [13].
  - R43, approved and not built yet: each key, file name, folder and heading of the model that moves, from and to; then their yes or no [14].
  - R46, approved and not built yet: each setting that now names the new part [15].
- When it is refused:
  - Upgrade > the version does not exist
  - Take out dropped parts > a place outside the project
  - Move earlier parts aside > the project has an install record
  - Move earlier work into the layout > its new place is taken
  - Move earlier work into the layout > a record Garura did not write
- What the product keeps:
  - In the install record: each part the person had and where it is kept [7], the retired parts [16], and what moved and what stayed of earlier work [17].
  - The settings [3], and the parts moved aside, unchanged [11].
  - R40, approved and not built yet: on a yes, the new version on the install record [12].
  - R42, approved and not built yet: on a no, the person's changed part as it is [13].
  - R43, approved and not built yet: on a yes, the model in the new version's shape [14].
  - R46, approved and not built yet: the settings, with the new name [15].
- What it sends: nothing.
- Rules:

  **What an upgrade changes, and the yes**
  - R40, approved and not built yet: Nothing in the project changes before the person's yes [12].
  - R40, approved and not built yet: On a yes the upgrade moves the project, records the new version and reports what changed [12].

  **The person's own instructions, agents and skills**
  - A part is the person's when no earlier install record lists it; a kept skill's page is renamed too, so the coding tool loads one skill of that name [2].
  - A part the same, byte for byte, as Garura's was Garura's, and nothing is kept [18] (proven by [19]).
  - Garura's instructions go beside an instructions file the project has, and always beside on an upgrade [20] [21] (proven by [22]).
  - The instructions laid are the project's rules for working with Garura, never Garura's development guide [23] (proven by [24]).
  - When Garura no longer lays a part at a kept place, the person's goes back [25] (proven by [26]).

  **A person's edit to an installed part**
  - R42, approved and not built yet: A part is changed when it differs from what the install laid [13].
  - R42, approved and not built yet: A changed part is replaced only on the person's yes [13].

  **The person's settings**
  - The settings added are where Garura keeps its work, the depth, the evidence, the checks, the screen flows, and the model of each step of each role that thinks, opus by default [3] [27].
  - An older setting of where issues live becomes the one tracker setting with the value it gave; "none" becomes local [3] (proven by [28]).
  - A setting written on one line is left as it is, and the file keeps its line endings [3] [8] (proven by [29] [30]).
  - The public installer's upgrade also writes Garura's new settings beside them, to compare [31].

  **A setting that names a renamed part**
  - R46, approved and not built yet: Only the name of a renamed part changes in a setting; every value the team set stays [15].

  **Parts the version dropped or renamed**
  - Only parts the last record lists are taken out, and only inside the project [4].
  - A part under an old name goes only when its page still carries that name; one no record lists is kept beside as the person's [10] (proven by [32] [33]).
  - The public installer keeps a part that left the version where it is, and on the record [34].
  - A place Garura no longer needs goes back to the person who had it [25] (proven by [26]).

  **Parts of a Garura before the 11 commands**
  - The names each earlier version laid are listed for that version; an unknown version uses the list of all others [35].
  - Only a project with no install record is moved this way [36].
  - A part whose name this version lays too is left to be kept beside as the person's [37].
  - Nothing is deleted, because the person may have edited a part [37].

  **Earlier work, moved into Garura's folder**
  - A file under version control moves with its history; other files move plainly [5] (proven by [38] [39]).
  - Decision records move only when each is Garura's; only the plan and the task list leave the old tasks folder [5] (proven by [40] [41]).
  - A model kept directly in the product place moves into a folder named after the repository's folder; loose screens stay when the repository holds several products [42] (proven by [43] [44]).
  - Garura's own source repository is never moved [5] (proven by [45]).

  **The model's shape**
  - R43, approved and not built yet: Only the model's shape moves: its keys, file names, folders and headings [14].
  - R43, approved and not built yet: Nothing moves before the person's yes [14].
- Acceptance criteria:

  **What an upgrade changes, and the yes**
  - R40, approved and not built yet: Given a project two releases behind, when an upgrade starts, then the person sees both versions and the notes of both releases before anything changes [12] (not proven by a test)
  - R40, approved and not built yet: Given the person says no, when the upgrade ends, then the project is as it was [12] (not proven by a test)
  - R40, approved and not built yet: Given the person says yes, when the upgrade ends, then the record holds the new version and the person sees what changed [12] (not proven by a test)
  - Must never: R40, approved and not built yet: an upgrade changes a file before the person's yes [12] (not proven by a test)

  **The person's own instructions, agents and skills**
  - Given the person's instructions file, agent and skill, when Garura is installed and upgraded, then all three are as they were, each kept once [2] [20] (proven by [22])
  - Given that project, when Garura is uninstalled, then each is back in its place [2] (proven by [22])
  - Must never: the project's own instructions file is changed [20] (proven by [22])
  - Must never: a part the same as Garura's is kept as the person's [18] (proven by [19])

  **A person's edit to an installed part**
  - R42, approved and not built yet: Given an installed part a person changed, when the project is upgraded, then the person sees the change and is asked before the part is replaced [13] (not proven by a test)
  - R42, approved and not built yet: Given the person says no, when the upgrade ends, then their changed part is as they left it [13] (not proven by a test)
  - Must never: R42, approved and not built yet: a changed part is replaced with no yes [13] (not proven by a test)

  **The person's settings**
  - Given settings a person wrote, when Garura is installed twice, then every line they wrote is there and each new setting is there once [3] (proven by [46] [47])
  - Given an older tracker setting, when Garura is installed, then the one tracker setting holds its value [3] (proven by [28])
  - Must never: a value a person set changes [3] (proven by [47])
  - Must never: a model of the settings is written into a command [48] (proven by [49])

  **A setting that names a renamed part**
  - R46, approved and not built yet: Given a setting that names a part the new version renamed, when the project is upgraded, then the setting names the new part [15] (not proven by a test)
  - Must never: R46, approved and not built yet: a setting keeps naming a part that is gone under its old name [15] (not proven by a test)
  - Must never: R46, approved and not built yet: a value the team set changes for any reason other than a rename [15] (not proven by a test)

  **Parts the version dropped or renamed**
  - Given a play an earlier install laid and recorded, when Garura is installed again, then it is retired [4] (proven by [50])
  - Given a part under its old name, when Garura is installed, then it goes and the project's own folders stay [10] (proven by [32])
  - Must never: a part no record lists is deleted [4] [10] (proven by [33])
  - Must never: a place outside the project is touched [4] (not proven by a test)

  **Parts of a Garura before the 11 commands**
  - Given v3.0.0 with two old plays, an old agent and the person's own skill, when it is upgraded, then the three old parts are moved aside unchanged and the person's skill stays [37] (proven by [51])
  - Given that project, when it is upgraded again, then nothing more moves [36] (proven by [51])
  - Must never: a skill of the person's own is moved [37] (proven by [51])
  - Must never: an old part is deleted [37] (proven by [51])

  **Earlier work, moved into Garura's folder**
  - Given earlier work at the root, when Garura is installed, then each place moves with its history [5] (proven by [38])
  - Given a new place that is there already, when Garura is installed, then the old place stays and is named [5] (proven by [52])
  - Must never: a file is deleted [5] (proven by [38])
  - Must never: what a model says changes [53] (proven by [54])

  **The model's shape**
  - R43, approved and not built yet: Given a model in the old shape, when the project is upgraded, then the person sees each part that moves before anything moves [14] (not proven by a test)
  - R43, approved and not built yet: Given the person says yes, when the upgrade ends, then the model has the new shape and every page says what it said before [14] (not proven by a test)
  - Must never: R43, approved and not built yet: the upgrade changes what the model says [14] (not proven by a test)
- Example: Ana's project ran v3.0.0. The upgrade moves its old plays aside and says MOVED AWAY, her own code-builder agent sits beside Garura's and the run says KEPT YOURS, her review stop is still on and the evidence setting is added with its default, and the model she kept at the root now sits in Garura's folder under "shop", with its history. For what is not built yet: she first reads the notes of the two releases since her version and says yes.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:11
- [2] code: garura:core/components/plays/install-garura/SKILL.md:47-50
- [3] code: garura:core/components/plays/install-garura/scripts/config_system.py:7-14
- [4] code: garura:core/components/plays/install-garura/scripts/install.py:369-400
- [5] code: garura:core/components/plays/install-garura/scripts/layout_move.py:28-44
- [6] code: garura:installer/install.sh:550-554
- [7] code: garura:core/components/plays/install-garura/scripts/persons_files.py:118-128
- [8] code: garura:core/components/plays/install-garura/scripts/config_system.py:173-185
- [9] code: garura:core/components/plays/install-garura/scripts/install.py:315-322
- [10] code: garura:core/components/plays/install-garura/scripts/install.py:403-446
- [11] code: garura:core/components/plays/install-garura/scripts/earlier_parts.py:60-62
- [12] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/upgrade-project/capability.md:26
- [13] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/upgrade-project/capability.md:29
- [14] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/upgrade-project/capability.md:31
- [15] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/upgrade-project/capability.md:30
- [16] code: garura:core/components/plays/install-garura/scripts/install.py:485-488
- [17] code: garura:core/components/plays/install-garura/scripts/install.py:329-332
- [18] code: garura:core/components/plays/install-garura/scripts/persons_files.py:4-7
- [19] test: garura:core/components/plays/install-garura/scripts/test_install.py:1046-1051
- [20] code: garura:core/components/plays/install-garura/SKILL.md:185-189
- [21] code: garura:installer/install.sh:217-230
- [22] test: garura:core/components/plays/install-garura/scripts/test_install.py:1898-1921
- [23] code: garura:core/components/plays/install-garura/scripts/install.py:340-346
- [24] test: garura:core/components/plays/install-garura/scripts/test_install.py:163-171
- [25] code: garura:core/components/plays/install-garura/scripts/install.py:490-493
- [26] test: garura:core/components/plays/install-garura/scripts/test_install.py:1052-1060
- [27] code: garura:core/components/plays/install-garura/scripts/config_system.py:34-39
- [28] test: garura:core/components/plays/install-garura/scripts/test_install.py:524-546
- [29] test: garura:core/components/plays/install-garura/scripts/test_install.py:578-584
- [30] test: garura:core/components/plays/install-garura/scripts/test_install.py:552-562
- [31] code: garura:installer/install.sh:586-592
- [32] test: garura:core/components/plays/install-garura/scripts/test_install.py:1242-1258
- [33] test: garura:core/components/plays/install-garura/scripts/test_install.py:1069-1077
- [34] code: garura:core/components/plays/install-garura/scripts/persons_files.py:172
- [35] code: garura:core/components/plays/install-garura/scripts/earlier_parts.py:26-29
- [36] code: garura:core/components/plays/install-garura/scripts/earlier_parts.py:42-45
- [37] code: garura:core/components/plays/install-garura/scripts/earlier_parts.py:4-8
- [38] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:114-133
- [39] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:134-139
- [40] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:160-169
- [41] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:175-180
- [42] code: garura:core/components/plays/install-garura/scripts/layout_move.py:22-26
- [43] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:196-219
- [44] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:220-231
- [45] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:232-241
- [46] test: garura:core/components/plays/install-garura/scripts/test_install.py:1843-1855
- [47] test: garura:core/components/plays/install-garura/scripts/test_install.py:563-576
- [48] code: garura:core/components/plays/install-garura/scripts/config_system.py:15-16
- [49] test: garura:core/components/plays/install-garura/scripts/test_install.py:602-615
- [50] test: garura:core/components/plays/install-garura/scripts/test_install.py:1259-1268
- [51] test: garura:core/components/plays/install-garura/scripts/test_install.py:1938-1958
- [52] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:146-159
- [53] code: garura:core/components/plays/install-garura/scripts/install.py:54-57
- [54] test: garura:core/components/plays/install-garura/scripts/test_install.py:1270-1282

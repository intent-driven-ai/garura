# Capability: Install or upgrade Garura in a project

Serves: bi-50

The public installer, run in the project's folder, or the admin tool, run from a clone, lays Garura's parts, settings and tools, keeps what the person had, and checks it runs [1] [2]. Run again, it upgrades [3].

**For:** a team setting up a project; people who build Garura install from a clone [4] [1].
**Out:** taking Garura out, which uninstall does; filling the project's own context, which starts empty [5].
**Recommended, not built, approved:** one engine (R44); guardrails (R39); upgrades shown first (R40); edits kept (R42); the model's shape moved (R43); renamed settings (R46).
**Recommended, approved, built:** the install lays both side panels today, and none for a coding tool that cannot show them (R80) [19].
**Never:** writes over the project's instructions file or a setting a person set; deletes earlier work; takes out a part no install recorded, apart from D18 [6] [7].

## Rules

- Both ways in share the scripts for the settings, the context system, the tools and the kept parts [8].
- With no version the latest release is taken; one that does not exist stops the run [9] [10].
- An install is an upgrade when the project already has Garura's settings [11].
- A re-install lays each part again in place, never a second copy [12] (proven by [13]).
- An install never changes what a product model says [14] (proven by [15]).
- Only one coding tool gets an install; one for the other stops before anything is written [16] (proven by [17]).
- As the person decided, an install or upgrade starts from a prompt run in their coding agent, and agents manage the rest; today the person runs the installer [18] [1].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Install with one line|person|a version, a project name, or none|the install and its version|the version does not exist: "Garura version '<version>' was not found."; no latest release: "Could not find the latest Garura release."; a word it does not know: "Unknown option: <word>"; a flag with no value: "<flag> requires a value"|
|Install from a clone|person who builds Garura|a folder, a coding tool|the install|the other coding tool: "the Codex installer is deprecated and installs nothing"; the clone is no Garura: "<path> is not a garura checkout"|
|Upgrade|person|as in Install with one line|the new version; the settings with what they lacked|the version does not exist: as in Install with one line|
|Check the install|product|the installed context tool|the tiers reached, the pages missing|the tool does not run: "the context tool did not run: <why>"; a tier is out of reach: "<tier> cannot be reached"; too old a language version: "the context tool needs <version> or newer"|
|Lay the tools|product|the version's tools|each tool, loaded|a tool does not load: "stopped: <why>"|
|Lay the side panels|product|the panels|both laid|none|
|Take out dropped parts|product|the last record|the parts retired|a place outside the project: no message, because it is never touched|
|Move earlier parts aside|product|the version before|the old parts, moved aside|the project has an install record: no message, because nothing moves|
|Move earlier work into the layout|product|earlier work|what moved, what stayed|its new place is taken: "<new> is there already, so <old> was not moved"; a record Garura did not write: no message, because its folder stays, named|

Messages shortened from the code.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/SKILL.md:9-17
- [2] code: garura:core/components/plays/install-garura/SKILL.md:35-51
- [3] code: garura:installer/install.sh:531-599
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/install-into-project/capability.md:4
- [5] code: garura:core/components/plays/install-garura/SKILL.md:105
- [6] code: garura:core/components/plays/install-garura/SKILL.md:185-192
- [7] code: garura:core/components/plays/install-garura/scripts/config_system.py:7-8
- [8] code: garura:core/components/plays/install-garura/scripts/context_system.py:6-7
- [9] code: garura:installer/install.sh:81-90
- [10] document: garura:README.md:187-190
- [11] code: garura:installer/install.sh:72-77
- [12] code: garura:core/components/plays/install-garura/SKILL.md:163
- [13] test: garura:core/components/plays/install-garura/scripts/test_install.py:340-346
- [14] code: garura:core/components/plays/install-garura/scripts/install.py:54-57
- [15] test: garura:core/components/plays/install-garura/scripts/test_install.py:1025-1037
- [16] code: garura:core/components/plays/install-garura/scripts/install.py:87-98
- [17] test: garura:core/components/plays/install-garura/scripts/test_install.py:459-477
- [18] person: statement-2026-12-17-c12.md:1
- [19] history: garura:4333345d52f81a1acae4d8f2169e8ad6a2eb1239:core/components/plays/install-garura/scripts/adapters/claude.py:124-138

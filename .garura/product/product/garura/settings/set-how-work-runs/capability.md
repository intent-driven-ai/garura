# Capability: Set how deep the commands work, which model does each job and how many tries a builder gets

Serves: bi-34

You choose one depth, light, standard or deep, and it sets every check; a check you set on its own wins [1] [2]. At light, risky work alone gets the standard checks [3]. You also choose each job's model, a builder's tries, when a stopped agent is woken and how work lands [4] [5]. A run says its settings in one line [6].

**For:** a team lead (A9); a person who types a depth with a command [1] [7].
**Out:** stops (C18); what each check does (C1 to C11); proving the depth kept (C19); upgrades (C12).
**Recommended, approved:** R61 to R65; R66 rejected.
**Never:** runs on a setting or a value it does not know; lets a risky part raise a setting of the whole run [8] [9].

## Rules

- What auto gives, light / standard / deep [10] [11]: evidence off / summary / full; fresh-review off / once / twice; reviewer-thinking low / medium / high; code-reviewers 1 / 3 / 4; test-writer same / separate / separate; hidden-tests off / all / all; quality-bar basic / checkpoint / every-task; doubt-check off / once / twice; screen-flows wires / wireframes / designed; quality-guard on, set only by hand.
- The depth is the one typed, else the project's, else standard [7].
- Evidence, fresh-review, hidden-tests, doubt-check and quality-guard are about the whole run [9].
- Decided: evidence is one switch, on keeps all, off none; today's levels stand until built [12] [10].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Set the depth|team lead|a level|the project's depth|a level it does not know: "<the settings file> says the depth is <value>, and it can be light, standard or deep."|
|Pick a depth for one run|a person|the command, a level|the run at that level|a level it does not know: "The command says the depth is <value>, and it can be light, standard or deep."|
|Set a check|team lead|the setting, a value|the value, over the depth|a value it does not know: "<the settings file> says <setting> is <value>, and it can be <the values allowed>."; a setting it does not know: "<the settings file> holds the setting <key>, which Garura does not know. Did you mean <the nearest>? The settings are depth, <each setting>."; checks not one to a line: "<the settings file> must give each check a line of its own under checks:, such as fresh-review: once."|
|Decide a run's settings|the product|the command, the issue, a level or none|each setting for each part, and one plain line|a level it does not know: as in Set the depth; a value it does not know: as in Set a check; a setting it does not know: as in Set a check|
|Set a job's model|team lead|the job or any part, a model|its model|none|
|Give an agent its effort|the product|the agent, the run's settings|its effort|none|
|Set the tries|team lead|the command, a number|a builder's rounds|none|
|Set when a stopped agent is woken|team lead|tokens, or default|a number|none|
|Set the merge style|team lead|squash, merge or rebase|how work lands|none|
|Set the evidence switch|team lead|on or off|all evidence, or none|a value it does not know: as in Set a check|
|Check who reads each setting|the product|the settings|a result|a setting nobody reads: "<setting> is read by nothing: remove it, or name its reader."|

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:48-57
- [2] code: garura:core/config.yaml:49-50
- [3] code: garura:core/components/commands/_shared/depth.py:12-15
- [4] code: garura:core/config.yaml:131-154
- [5] code: garura:core/config.yaml:156-169
- [6] code: garura:core/components/commands/_shared/depth.py:304-312
- [7] code: garura:core/components/commands/_shared/depth.py:8-11
- [8] code: garura:core/components/commands/_shared/settings.py:12
- [9] code: garura:core/components/commands/_shared/settings.py:49-50
- [10] code: garura:core/components/commands/_shared/settings.py:33-45
- [11] document: garura:docs/adr/078-how-much-a-run-checks-and-writes-down-is-a-setting.md:26-37
- [12] person: statement-2026-12-21-c20.md:1

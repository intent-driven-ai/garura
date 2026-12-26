---
id: standards/shared-script-outside-a-run-reads-the-project-setting
title: Outside a command's run, a shared script reads the project's own setting
conditions:
  part: a shared script that a command's run hands a decision, and that a person or an agent also runs by itself
evolve_when: a shared script can no longer be run outside a command's run
provenance: learned:1216
seen_on: #1216
---

# Outside a command's run, a shared script reads the project's own setting

## Topic

Where a shared script takes a setting from when no run decided it.

## Conditions

- part: a shared script that a command's run hands a decision, and that a person or an agent also runs by itself

## Recommendation

Take the value in this order: what the run decided; else what the project's config sets; else the default, also when the config says `auto`. Say in the answer who decided it (the run, the config or the default). When the config holds a value the script does not know, stop with that error and never go on with the default. Test each of these cases in one table: nothing set, `auto`, each value, and a wrong value.

## Rationale

Sessions now run `pick_tests.py` by hand when no command runs, so a project that asks for the full suite has to get it there too. The change reads the setting through the shared settings script, and one test goes through every value.

## Evolve when

a shared script can no longer be run outside a command's run

## Provenance

learned from #1216

# Feature: Set which model does each job, and how many tries it gets

Serves: bi-51   ·   Stage: confirmed - 2026-12-28

## Intent
A team names the model of each job, the rounds a builder gets before a person is asked, and when an agent that stopped is woken again, so judgment gets a strong model, the rest a cheaper one, and no job goes on without end [1] [2] [3] [4].

## Context
- Who: a team lead, who edits the project's settings of Garura, with no sign-in (A9) [2]; the product, when it writes an agent's brief [5]. For what is approved and not built: the maker of a part, who names its default [6].
- Depends on: A9, Q23.
- Read first: bi-51; the capability's rules; Set how deep the commands work.
- Out of scope: reviewers refused on the builder's model (C7); what a build or a fix does when the tries run out (C5, C6); writing a handoff and going on from it (C19); recording the effort or the model, time and cost of a step (C19, R60).

## Expectation
- What the person sees and enters:
  - A model for each step (ask, design, fix) of each role that thinks, and one each for the test writer, the builder, the reviewers and the second code reviewer [2] [7].
  - reviewer-thinking, set to low, medium or high [8].
  - A whole number of tries for /build-work, and one for /fix-work [3] [9].
  - One number of tokens for waking an agent, or default, which keeps each agent's own [4].
  - R63, approved and not built yet: a model for any skill or agent, by its name, so each part runs on the right model [6] [10].
  - R64, approved and not built yet: the part to move, and its new model [11].
- When it is refused:
  - Set a check > a value it does not know
- What the product keeps:
  - Each job's model, the two numbers of tries and the number of tokens, in the project's settings of Garura [2] [3] [4].
  - The effort, beside the agent's brief [5].
  - R63, approved and not built yet: each part's model the team set, in those settings; each part's default model and effort, in the part itself [6].
  - R64, approved and not built yet: the eval's result; the new model only when the eval passes [11].
  - R65, approved and not built yet: for each step, the model and effort chosen [12].
- What it sends:
  - When the coding agent's session forces another effort, a note that names the session's effort and the one it replaces [5].
  - R64, approved and not built yet: the eval's result, to the person who asked for the move [11].
- Rules:

  **The model of each job**
  - Any name is taken; a step of a role that thinks with none runs on opus [13].
  - Every command runs on sonnet, whatever the settings say [14].
  - An older config's think or writer model is kept, and nothing reads it; under Q23 this stands, and Garura's README is corrected [15] [16].
  - No single "thinking" model is read [15] [16].
  - Nothing refuses the test writer and the builder on one model (suspected defect D26) [2] [17].

  **The effort of each agent**
  - The reviewers are the fresh-eyes reviewer, the code reviewer, and the security, coverage, accessibility and performance auditors [18].
  - A reviewer that reads only the risky parts, or doubts a risky approach, thinks as hard as the risky parts ask for [5] [19].
  - Every other agent works at the effort its own file names [5].

  **The tries of a builder**
  - With no number, or one that is not a whole number above 0, the builder gets 3 tries [3] [9] [20] [21].
  - A task whose tests still fail, or whose build still breaks, after the last try stops and asks the person; a fix does the same [22] [23] [24] [25].

  **Waking an agent that stopped**
  - An agent that finished its job always gets a new one [26] [27]; one that stopped is woken as its own file says: always, never, or at a number of tokens [4] [28]. Under that number it is woken; over it, a new agent goes on from its handoff [4].
  - The project's number replaces only the number of the agents that say "at"; always and never stay; a value that is not a whole number above 0 keeps each agent's own [28].
  - An agent's own file that says nothing means it is never woken [28].

  **The model of any part (R63, approved and not built yet)**
  - The recommendations R63, R64 and R65 were approved on 2026-12-21 [16].
  - R63, approved and not built yet: One written rule gives the model and effort of each kind of part [6] [29].
  - R63, approved and not built yet: A model the team sets wins over the part's default [6].
  - R63: Today the settings name a model for each step of each role that thinks and for the test writer, the builder and the reviewers only (Q23) [30].

  **A part moved to another model on the record of its runs (R64, approved and not built yet)**
  - R64, approved and not built yet: The person decides the move; the record of runs is what they decide from [11].
  - R64, approved and not built yet: A move whose eval fails does not land, and the person is told [11].
  - R64: Today each run keeps the model, time and cost of each start of an agent (fn-show-run-cost) [31].

  **Model and effort chosen when a step runs (R65, approved and not built yet)**
  - R65, approved and not built yet: It is used only once the records of runs show it pays [12].
  - R65: Today each step's model is the one the settings name, and its effort the one its file or the depth names [30].
- Acceptance criteria:

  **The model of each job**
  - Given the delivery lead's design step on fable, when /shape-work's lead designs, then it runs on fable and its fix step on opus [13] (proven by [32])
  - Given an older config with think: opus, when a command starts, then nothing runs on it because of that line [15] (proven by [33])
  - Given any command, when it is laid, then it runs on sonnet [14] (proven by [32])
  - Must never: a step of a role that thinks runs with no model [13] (proven by [32])
  - Must never: a command's own session is told to run on a model the settings name [14] (proven by [33])

  **The effort of each agent**
  - Given the depth light, standard or deep, when a code reviewer's brief is written, then its effort is low, medium or high [8] (proven by [34])
  - Given reviewer-thinking set to high at light, when a code reviewer's brief is written, then its effort is high [8] (proven by [34])
  - Given the session forces another effort, when a brief is written, then the note names both [5] (proven by [35])
  - Must never: an agent is started with no effort [5] (proven by [36])
  - Must never: an agent that reviews nothing takes its effort from the depth [19] (proven by [36])

  **The tries of a builder**
  - Given /fix-work's tries set to 2, when a fix starts, then the builder gets 2 rounds [21] (proven by [37])
  - Given no settings, when a fix starts, then the builder gets 3 rounds [21] (proven by [37])
  - Given 3 tries, when the third round of a task still fails, then the task stops and asks [22] [24] (proven by [38])
  - Must never: a builder gets a round more than the number set [24] [25] (proven by [38])
  - Must never: a value of 0 leaves a builder with no round at all [20] [21] (not proven by a test)

  **Waking an agent that stopped**
  - Given no number set, when the tech lead stops in the middle of its job, then it is woken under 600000 tokens, its own number [28] (proven by [39])
  - Given the project's number 1000, when the tech lead's rule is read, then it is woken under 1000 tokens [28] (proven by [39])
  - Given the project's number 1000, when the fresh-eyes reviewer's rule is read, then it is never woken [28] (proven by [39])
  - Must never: an agent that says never is woken because of the project's number [28] (proven by [39])
  - Must never: an agent that handed in its finished job is woken [26] [27] (not proven by a test)

  **The model of any part (R63, approved and not built yet)**
  - R63, approved and not built yet: Given a team sets a skill's model, when the skill runs, then it runs on that model [6] (not proven by a test)
  - R63, approved and not built yet: Given a part with no model set by the team, when it runs, then it runs on the model and effort its maker named [6] (not proven by a test)
  - Must never: R63, approved and not built yet: a part names no model or no effort [6] [29] (not proven by a test)
  - Must never: R63, approved and not built yet: a model the team set is passed over for the part's default [6] (not proven by a test)

  **A part moved to another model on the record of its runs (R64, approved and not built yet)**
  - R64, approved and not built yet: Given the record shows a part costly for a simple job, when the person moves it to a cheaper model and the eval passes, then the part runs on that model [11] (not proven by a test)
  - R64, approved and not built yet: Given the eval fails on the new model, when the move is asked, then the part stays on its model [11] (not proven by a test)
  - Must never: R64, approved and not built yet: a move lands before its eval passes [11] (not proven by a test)
  - Must never: R64, approved and not built yet: a part is moved with no person asking [11] (not proven by a test)

  **Model and effort chosen when a step runs (R65, approved and not built yet)**
  - R65, approved and not built yet: Given the records show it pays, when a step runs, then its model and effort are chosen by what it must do [12] (not proven by a test)
  - R65, approved and not built yet: Given the records do not show it pays, when a step runs, then it runs on the model the settings name [12] [30] (not proven by a test)
  - Must never: R65, approved and not built yet: a step's model is chosen at run time before the records show it pays [12] (not proven by a test)
  - Must never: R65, approved and not built yet: a step runs with no model or no effort [12] (not proven by a test)
- Example: a team sets the product manager's ask step to sonnet, so collecting what the model needs costs less while writing the pages stays on opus. Its tests run for an hour, so it sets /build-work's tries to 2, and a task that cannot pass reaches a person sooner. Its sessions grow slow on long contexts, so it sets the number of tokens to 300000, and a product manager that holds more than that hands over to a new one with its handoff.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-19-to-26.md:6
- [2] code: garura:core/config.yaml:170-175
- [3] code: garura:core/config.yaml:201-205
- [4] code: garura:core/config.yaml:193-197
- [5] code: garura:core/components/commands/_shared/agent_brief.py:498-503
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:31
- [7] code: garura:core/config.yaml:176-193
- [8] code: garura:core/config.yaml:97-99
- [9] document: garura:README.md:256-257
- [10] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:29
- [11] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:34
- [12] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:35
- [13] code: garura:core/components/commands/_shared/handoff.py:487-496
- [14] code: garura:core/components/commands/_shared/run_check.py:581-583
- [15] code: garura:core/components/plays/install-garura/scripts/config_system.py:15-16
- [16] person: statement-2026-12-21-c20.md:1
- [17] document: garura:README.md:254
- [18] code: garura:core/components/commands/_shared/depth.py:134-135
- [19] code: garura:core/components/commands/_shared/depth.py:400-405
- [20] code: garura:core/components/commands/_shared/run_check.py:589-591
- [21] code: garura:core/components/commands/fix-work/scripts/fix_run.py:208-210
- [22] document: garura:core/components/commands/build-work/reference/ice.md:47
- [23] document: garura:core/components/commands/fix-work/reference/ice.md:49
- [24] code: garura:core/components/commands/build-work/scripts/run_checks.py:530
- [25] code: garura:core/components/commands/fix-work/SKILL.md:128
- [26] document: garura:README.md:87-90
- [27] code: garura:core/components/commands/_shared/handoff.py:537-538
- [28] code: garura:core/components/commands/_shared/handoff.py:504-518
- [29] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/model-routing/capability.md:38
- [30] code: garura:core/config.yaml:170-193
- [31] code: garura:core/components/commands/_shared/usage.py:1-27
- [32] test: garura:core/components/commands/_shared/test_settings.py:467-477
- [33] test: garura:core/components/commands/_shared/test_settings.py:457-465
- [34] test: garura:core/components/commands/_shared/test_settings.py:220-225
- [35] test: garura:core/components/commands/_shared/test_settings.py:227-229
- [36] test: garura:core/components/commands/_shared/test_settings.py:211-218
- [37] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:641-648
- [38] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:243-250
- [39] test: garura:core/components/commands/_shared/test_handoff.py:716-721

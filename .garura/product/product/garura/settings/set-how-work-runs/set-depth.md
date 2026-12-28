# Feature: Set how deep the commands work

Serves: bi-51   ·   Stage: confirmed - 2026-12-28

## Intent
A team sets one depth for the project, light, standard or deep, and one word then chooses how much each run checks and writes down, while a check the team set itself wins, a person may type another depth for one run, and a setting or a value Garura does not know stops the run [1] [2] [3] [4] [5].

## Context
- Who: a team lead, who edits the project's settings of Garura in the repository, with no sign-in (A9) [2]; a person who types a command in the coding agent at the project, with no sign-in [6]; the product, when it decides a run's settings [7]. For what is approved and not built: Garura's maintainer, for Garura's own settings [8].
- Depends on: A9, Q27, Q57.
- Read first: bi-51; the capability's rules, whose table says what each check is at each depth; Set which model does each job, and how many tries it gets.
- Out of scope: what each check does inside its command (C1 to C11); proving at the close that the depth was kept and that the person really typed it (C19); what a run record holds (C19); the yes to risky work, asked whatever the switches say; the tries, the models, the wake number and the merge style, which refuse nothing.

## Expectation
- What the person sees and enters:
  - In the project's settings, one line for the depth: light, standard or deep [2].
  - Beside it, each check on a line of its own: evidence and screen-flows by themselves; the others under checks, or with their whole name, such as checks.code-reviewers; auto or one of the check's values [9] [10].
  - After any command, "--depth light", "--depth standard" or "--depth deep", once for that run [6] [11].
  - In each run, one plain line: "Depth: <level>, from <where>.", then "You set ...", "Raised to standard: ..." with each part and why, and "So: ..." with what each setting comes to [12] [13] [14].
  - When a run stops at its settings: the setting, its value and what it can be, or the nearest name [15] [16].
  - Decided, not built yet: one switch for the evidence of the project, on or off [17].
  - R61, approved and not built yet: one list; for each setting, what it means and the command or tool that reads it [8].
  - R62, approved and not built yet: the one settings file, and one folder beside it for every other settings file [18].
- When it is refused:
  - Set the depth > a level it does not know
  - Pick a depth for one run > a level it does not know
  - Set a check > a value it does not know
  - Set a check > a setting it does not know
  - Set a check > checks not one to a line
  - Decide a run's settings > a level it does not know
  - Decide a run's settings > a value it does not know
  - Decide a run's settings > a setting it does not know
  - Set the evidence switch > a value it does not know
  - Check who reads each setting > a setting nobody reads
- What the product keeps:
  - The depth and each value set, in the project's settings of Garura [2] [9].
  - The depth typed, in the run of the command, so each later step of the run asks for it again [4].
  - The settings of the run, with the plain line [19] and each risky part with its word [7].
  - Nothing when a setting is refused: the run does not start [20].
  - Decided, not built yet: with the evidence switch on, every run's evidence, a skipped stop included; with it off, no evidence at all [17].
  - R61, approved and not built yet: the list of who reads each setting, for Garura's source and for each project [8].
  - R62, approved and not built yet: each other settings file, in that folder [18].
- What it sends: nothing; what the settings come to stands in the one line of each run [12]. Decided, not built yet: that line names the evidence switch too [17].
- Rules:

  **The depth of the project**
  - With no depth set, the depth is standard [4].
  - Each check on auto, or not written, takes the value the capability's table gives at that depth [21] [22].
  - quality-guard is on at every depth, and is changed only by setting it [21].

  **Another depth for one run**
  - What the person typed wins over the project's depth, and the project's over standard [4].
  - The typed depth is a preset like the project's: a check the team set still wins [23].

  **One check set by itself**
  - A value set wins over the depth typed or kept, also for each risky part [3] [24].
  - On and off may be written as true, false, yes or no [25].
  - auto, or quality-guard on, counts as not set [15].
  - fresh-review risky reads only the risky features, once; with nothing risky nobody reads them [26].

  **A risky part at light**
  - Risky means touching sign-in, permissions, secrets, money, deletion, or health or identity records; a name, a phone number or an email alone is not [7] [27].
  - A feature is read by its title, Intent, what it keeps and sends; a task by its block and its features; a defect by its report and its feature [7].
  - A part nothing describes counts as risky [7] [28].

  **A setting or a value Garura does not know**
  - An unknown value or key is an error, never a default [5].
  - A key with no name near one Garura knows is left alone, so an older config stops nothing [29].
  - "on" for doubt-check and screen-flows, and version 3's evidence block, are read, not refused [30] [31].

  **One line that says what the settings come to**
  - Only the settings this command uses are named [32].
  - When the team's value also holds for what is risky, the line says so [12].
  - With fresh-review off, the line says the person is the only one who checks the documents [13].

  **One switch for the evidence (decided, not built yet)**
  - Today evidence has three levels, off, summary and full, set by the depth (off at light, summary at standard, full at deep) or by hand, and only full records a skipped stop [33] [34] [35].
  - Decided, not built yet: The switch is for the whole project: no command and no depth turns it another way [17].
  - Decided, not built yet: Off keeps nothing: a person's answers at the stops, the review and QA verdicts and the findings they accepted are not kept either (Q27) [17] [36].

  **Who reads each setting (R61, approved and not built yet)**
  - The recommendations R61 and R62 were approved on 2026-12-21 [17].
  - R61, approved and not built yet: The check runs on Garura's source and on each project that has Garura [8].
  - R61, approved and not built yet: A setting of a command that no longer exists fails, as one nobody reads [8].
  - R61: Today a setting Garura does not know stops a run, and nothing names who reads a setting it knows [5].

  **One folder for the other settings files (R62, approved and not built yet)**
  - R62, approved and not built yet: A tool's own settings stay with the tool, and a command's own lookup tables stay with the command [18].
  - R62: Today nothing says where a new settings file goes [37].
- Acceptance criteria:

  **The depth of the project**
  - Given the depth light and no check set, when a run of /build-work is decided, then the test writer is "same" and the quality bar "basic" (Q57) [61] (not proven by a test of today)
  - Given no depth in the settings and none typed, when a run is decided, then it works at standard [4] (proven by [39])
  - Given the depth deep, when a run of /review-work is decided, then it has 4 code reviewers and evidence "full" [21] (proven by [38])
  - Must never: a check on auto takes a value other than the one the table gives at the depth [21] (proven by [38])
  - Must never: a depth it does not know, such as "quick", runs at any depth [40] (proven by [39])

  **Another depth for one run**
  - Given the project at light, when a person types "--depth deep", then the run works at deep, from what the person typed [4] (proven by [41])
  - Given a depth typed at the start of a run, when a later step decides the settings again, then it gets the same depth [4] (proven by [42])
  - Given the project at deep with one code reviewer set, when a person types "--depth standard", then the run has one code reviewer and evidence "summary" [23] (proven by [43])
  - Must never: a level it does not know, such as "fast", runs the command [40] (proven by [44])
  - Must never: the typed depth changes the project's settings [4] (not proven by a test)

  **One check set by itself**
  - Given code-reviewers set to 1 at deep, when a review is decided, then it has one reviewer, "you set it", for every part [3] (proven by [45])
  - Given doubt-check set to once at light, when a build is decided, then it has one doubt check [3] (proven by [46])
  - Given screen-flows written "false", when a run is decided, then it is off [25] (proven by [47])
  - Must never: a value set is changed by the depth or by a risky part [24] (proven by [45])
  - Must never: setting one check moves another [3] (proven by [48])

  **A risky part at light**
  - Given light and a feature that keeps a date of birth, when a run is decided, then that feature gets the standard values and its word is named [7] (proven by [49])
  - Given light and one risky task, when a review is decided, then that task gets 3 reviewers and the others 1 [7] (proven by [50])
  - Given standard or deep, when a run is decided, then nothing is raised [7] (proven by [51])
  - Must never: a risky part raises a setting of the whole run [52] (proven by [53])
  - Must never: a value the team set is raised [54] (proven by [45])

  **A setting or a value Garura does not know**
  - Given evidence set to "sometimes", when a run starts, then it stops and says "it can be auto, off, summary or full" [15] (proven by [55])
  - Given "evidense: off", when a run starts, then it stops and asks "Did you mean evidence?" [16] (proven by [56])
  - Given an older config's review-pr block, when a run starts, then it runs [29] (proven by [56])
  - Must never: on is offered as an allowed value of doubt-check or screen-flows [30] (proven by [57])
  - Must never: a value or a level it does not know, such as evidence set to "sometimes", is run as a default [5] (proven by [58])

  **One line that says what the settings come to**
  - Given code-reviewers set to 1, when /review-work is decided, then the line holds "You set checks.code-reviewers: 1" [12] (proven by [45])
  - Given light and a risky feature, when a run is decided, then the line holds "Raised to standard" [12] (proven by [59])
  - Given light and /specify-product, when its run is decided, then the line says the person is the only one who checks it [13] (proven by [60])
  - Must never: a setting this command does not use is named in the line [32] (not proven by a test)
  - Must never: a setting this command uses is left without its words [13] (proven by [45])

  **One switch for the evidence (decided, not built yet)**
  - Decided, not built yet: Given the switch on, when a run skips the stop of /review-work, then the run's evidence and the skipped stop are both kept [17] (not proven by a test)
  - Decided, not built yet: Given the switch off, when a run closes, then no evidence of it is kept [17] (not proven by a test)
  - Must never: Decided, not built yet: part of the evidence is kept while the switch is off, a person's answers and the verdicts included [17] [36] (not proven by a test)
  - Must never: Decided, not built yet: the depth decides whether evidence is kept [17] (not proven by a test)

  **Who reads each setting (R61, approved and not built yet)**
  - R61, approved and not built yet: Given a setting the list names, when a person reads the list, then it says what the setting means and who reads it [8] (not proven by a test)
  - R61, approved and not built yet: Given a setting nobody reads in a project's settings, when the check runs, then it fails and names that setting [8] (not proven by a test)
  - Must never: R61, approved and not built yet: a setting nobody reads passes the check [8] [37] (not proven by a test)
  - Must never: R61, approved and not built yet: the check runs on Garura's source alone and skips a project [8] (not proven by a test)

  **One folder for the other settings files (R62, approved and not built yet)**
  - R62, approved and not built yet: Given a new settings file that is not a tool's own, when it is added, then it sits in the folder beside the one settings file [18] (not proven by a test)
  - R62, approved and not built yet: Given a tool's own settings, when Garura is laid, then they stay with the tool [18] (not proven by a test)
  - Must never: R62, approved and not built yet: a settings file other than the one settings file and a tool's own sits outside the folder [18] (not proven by a test)
  - Must never: R62, approved and not built yet: a tool's own settings are moved into the folder [18] (not proven by a test)
- Example: a team building an internal tool sets the depth to light, and screen-flows to designed. Its next /review-work starts one code reviewer and keeps no run record, while /design-ux draws designed pages. The task "refund a cancelled visit" touches money, so the line of its build says "Depth: light, from the config. Raised to standard: task 3 (it touches money)." A developer types /build-work --depth deep for one payment change, and the next build is back at light. When somebody writes "fresh-reviews: once", /shape-work stops and asks whether they meant checks.fresh-review.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-19-to-26.md:6
- [2] code: garura:core/config.yaml:71-80
- [3] code: garura:core/components/commands/_shared/depth.py:277-288
- [4] code: garura:core/components/commands/_shared/depth.py:8-11
- [5] code: garura:core/components/commands/_shared/settings.py:12
- [6] code: garura:core/components/commands/build-work/SKILL.md:6
- [7] code: garura:core/components/commands/_shared/depth.py:12-20
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/settings/capability.md:46
- [9] code: garura:core/config.yaml:82-152
- [10] code: garura:core/components/commands/_shared/settings.py:223-243
- [11] code: garura:core/config.yaml:77
- [12] code: garura:core/components/commands/_shared/depth.py:328-338
- [13] code: garura:core/components/commands/_shared/depth.py:78-117
- [14] code: garura:core/components/commands/_shared/depth.py:335-336
- [15] code: garura:core/components/commands/_shared/settings.py:189-199
- [16] code: garura:core/components/commands/_shared/settings.py:209-212
- [17] person: statement-2026-12-21-c20.md:1
- [18] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/settings/capability.md:47
- [19] code: garura:core/components/commands/_shared/depth.py:472-479
- [20] code: garura:core/components/commands/_shared/depth.py:503-516
- [21] code: garura:core/components/commands/_shared/settings.py:48-62
- [22] document: garura:docs/adr/078-how-much-a-run-checks-and-writes-down-is-a-setting.md:26-37
- [23] code: garura:core/components/commands/_shared/settings.py:4-6
- [24] code: garura:core/config.yaml:72-73
- [25] code: garura:core/components/commands/_shared/settings.py:178-180
- [26] code: garura:core/components/commands/_shared/depth.py:285-287
- [27] code: garura:core/components/commands/_shared/depth.py:57-68
- [28] code: garura:core/components/commands/_shared/depth.py:361-371
- [29] code: garura:core/components/commands/_shared/settings.py:234-240
- [30] code: garura:core/components/commands/_shared/settings.py:63-64
- [31] code: garura:core/components/commands/_shared/settings.py:183-186
- [32] code: garura:core/components/commands/_shared/depth.py:121-132
- [33] code: garura:core/components/commands/_shared/settings.py:49
- [34] code: garura:core/config.yaml:83-86
- [35] code: garura:core/components/commands/_shared/run_check.py:1175-1183
- [36] person: statement-2026-12-21-last.md:2
- [37] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/settings/capability.md:42
- [38] test: garura:core/components/commands/_shared/test_settings.py:55-61
- [39] test: garura:core/components/commands/_shared/test_depth.py:84-98
- [40] code: garura:core/components/commands/_shared/settings.py:202-206
- [41] test: garura:core/components/commands/_shared/test_depth.py:84-89
- [42] test: garura:core/components/commands/_shared/test_depth.py:91-93
- [43] test: garura:core/components/commands/_shared/test_settings.py:79-82
- [44] test: garura:core/components/commands/_shared/test_depth.py:95-96
- [45] test: garura:core/components/commands/_shared/test_settings.py:63-77
- [46] test: garura:core/components/commands/_shared/test_settings.py:98-107
- [47] test: garura:core/components/commands/_shared/test_settings.py:193-196
- [48] test: garura:core/components/commands/_shared/test_settings.py:160-162
- [49] test: garura:core/components/commands/_shared/test_depth.py:107-115
- [50] test: garura:core/components/commands/_shared/test_depth.py:129-137
- [51] test: garura:core/components/commands/_shared/test_depth.py:155-158
- [52] code: garura:core/components/commands/_shared/settings.py:66-68
- [53] test: garura:core/components/commands/_shared/test_settings.py:84-107
- [54] code: garura:core/config.yaml:72-75
- [55] test: garura:core/components/commands/_shared/test_settings.py:452-455
- [56] test: garura:core/components/commands/_shared/test_settings.py:173-181
- [57] test: garura:core/components/commands/_shared/test_settings.py:128-137
- [58] test: garura:core/components/commands/_shared/test_settings.py:164-171
- [59] test: garura:core/components/commands/_shared/test_settings.py:84-96
- [60] test: garura:core/components/commands/_shared/test_settings.py:120-126
- [61] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/commands/_shared/settings.py:33-45

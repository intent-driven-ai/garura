# Feature: Design how the product is built

Serves: bi-40   ·   Stage: confirmed - 2026-12-28

## Intent
The design names what the product is built with, gives every action an interface and every kept thing its storage, and says how the running product is watched, tested and built, so a builder never decides any of these alone [1].

## Context
- Who: the product, as the tech lead [2]. For what is approved and not built: a tech lead or a developer confirms an update of the architecture (R3) [3].
- Depends on: A1, A67.
- Read first: bi-40; the capability's rules; the Actions tables and what the product model keeps.
- Out of scope: arguing a technology the repository or the person already chose; wording a refusal, which stays in the Actions table; what the product keeps, which the product model decides; writing the tests, and setting up the logs, measures or alerts, which builders do; making an architecture choice, which a person does; accepting a record outside a run of the design (R4, rejected).

## Expectation
- What the person sees and enters: nothing before the design is written. In the design they approve, they see:
  - The stack, each part with its version and the official page that backs it [2].
  - One table for each capability, one row for each action: how it is called, its input with the feature page's limits, its result, how a retry is recognised, and its error codes [4].
  - One entry for each thing the product keeps, named as the product model names it: its fields and kinds, what is unique, what must never be stored, how long it is kept, and its states [5].
  - Two to four questions someone running the product will ask, each taken from the product's actions and refusals, with the log, measure or alert that answers it by name; or one line, "Nothing to watch:" with why [6] [7].
  - The tests part: the test command, the build command or "none" with why, and how the tests are spread: most check the rules fast, fewer the parts together, a few whole journeys [8].
  - R3, approved and not built yet: when the project outgrew its architecture, the update proposed, what held before and why it changes; they confirm it, change it or refuse it [3].
  - R7, approved and not built yet: a choice nobody has made, named where the work stands, and what the work followed instead [9] [10].
- When it is refused:
  - Design the build > the check still fails after its one round of fixes
- What the product keeps:
  - The stack, the interfaces and the one error list, the storage, the watching part, the test command and the build command of the technical design [2] [4] [5] [6] [8].
  - R3, approved and not built yet: the design, updated; what held before, readable, with why it changed [3].
  - R7, approved and not built yet: the open choice, named; where each part of the design came from: the issue's own context, the project's context, Phoenix context, or beyond it (the web, the model) [9] [10].
- What it sends: nothing.
- Rules:

  **The stack**
  - When a run starts, a script reads what the repository already uses: its dependencies and versions, the test command, linters, the build pipeline, a quality bar and records that are there [11].
  - What the repository or the person names is used at its version; when the product cannot work with it, it stays and becomes a question; otherwise the smallest stack that does the job [2].
  - Each part cites one official page, or says UNVERIFIED [2] [12].
  - A dependency the repository uses and the design does not name is a warning [13].

  **The interfaces**
  - A superseded or dropped capability, and the sources of the model, need no interface [14].
  - A refusal is named by its row or its message; one no person sees needs no code [14] (proven by [15]).
  - A code is in capital letters joined by underscores and stands in the one error list [14].
  - A later change adds a code and never changes what one means [4].

  **The storage**
  - A rule that protects correctness, such as a unique key or a check, sits where the data lives when the stack allows; one that stays in code says why [5] [16].
  - A thing is matched to its entry by its name [17].

  **Watching the running product**
  - A log says why one case failed, a measure how often or how slow, an alert fires on what people feel [6].
  - Nothing to watch is for a product where nothing runs, such as a library or a tool a person reads [6].

  **The test and build commands**
  - Each line the feature pages say must never happen becomes a test, and tests check outcomes, not calls [8].
  - With code repositories set, the design may give a repository a test and a build command of its own, and that one runs for it [18]; else the design's one (A67).

  **Updating the architecture as the project changes**
  - R3, approved and not built yet: The architecture is set once for the project and updated as the project changes [19].
  - R3, approved and not built yet: An update holds only once a person confirmed it [3].

  **A missing architecture choice**
  - R7, approved and not built yet: Nothing stops for a missing architecture choice: no page asks the person before the design is written [10].
  - R7, approved and not built yet: When a technical design is needed, the tech lead asks the context tool for what it needs and designs from what comes back [10].
  - R7, approved and not built yet: The architecture can evolve, and nothing blocks on it [9].
  - R7, approved and not built yet: Where the architecture and the context are silent, the work follows the code that is there (A1).
- Acceptance criteria:

  **The stack**
  - Given a stack line with neither an address nor UNVERIFIED, when the check runs, then it fails [12] (proven by [20])
  - Given a repository with dependency files, when the run starts, then what it uses is read with its versions [11] (proven by [21])
  - Given a dependency the design drops, when the check runs, then it warns [13] (proven by [21])
  - Must never: a technology the repository already uses is replaced in silence [2] [13] (proven by [21])
  - Must never: a choice cites a page that is not official [2] (not proven by a test)

  **The interfaces**
  - Given an action with no interface, when the check runs, then it fails naming the action [14] (proven by [22])
  - Given a refusal with two codes, when the check runs, then it fails [14] (proven by [22])
  - Given an interface with no retry, when the check runs, then it fails [14] (proven by [22])
  - Must never: a code outside the one error list passes [14] (proven by [22])
  - Must never: an interface no action needs is written [4] (not proven by a test)

  **The storage**
  - Given a thing with no storage entry, when the check runs, then it fails naming the thing [17] (proven by [23])
  - Given every thing with its entry, when the check runs, then it passes [17] (proven by [24])
  - Must never: a thing the model keeps is left with no storage [17] (proven by [23])
  - Must never: what must never be stored is left unsaid for a thing that holds it [5] (not proven by a test)

  **Watching the running product**
  - Given no watching part, when the check runs, then it fails [25] (proven by [26])
  - Given "Nothing to watch" with no reason, when the check runs, then it fails [25] (proven by [26])
  - Given a question with nothing that answers it, when the check runs, then it fails [25] (proven by [26])
  - Must never: a log, measure or alert holds a secret or personal data [6] (not proven by a test)
  - Must never: more than four questions pass [25] (proven by [26])

  **The test and build commands**
  - Given a design with no test command, when the check runs, then it fails [27] (proven by [28])
  - Given a design with no build command line, when the check runs, then it fails [27] (proven by [29])
  - Given "Build command: none" with no reason, when the check runs, then it fails [27] (proven by [30])
  - Given a design that gives api a test command of its own, when api's tests run, then that command runs [18] (not proven by a test)
  - Must never: a design passes with neither command named [27] (proven by [28])
  - Must never: the build command is left out in silence [27] (proven by [29])

  **Updating the architecture as the project changes**
  - R3, approved and not built yet: Given a design the project has outgrown, when a person confirms an update, then the design holds the new choice and what held before stays readable with why it changed [3] (not proven by a test)
  - R3, approved and not built yet: Given an update no person has confirmed, when later work reads the design, then it finds what held before [3] (not proven by a test)
  - Must never: R3, approved and not built yet: what held before is erased by an update [3] (not proven by a test)
  - Must never: R3, approved and not built yet: an update holds without a person's yes [3] (not proven by a test)

  **A missing architecture choice**
  - R7, approved and not built yet: Given an architecture choice nobody has made, when the design is needed, then it is written from what the context tool gives back, with no page asking first [10] (not proven by a test)
  - R7, approved and not built yet: Given an architecture choice nobody has made, when the design is read, then the choice stands named as open [9] (not proven by a test)
  - Must never: R7, approved and not built yet: work waits because an architecture choice is missing [9] [10] (not proven by a test)
  - Must never: R7, approved and not built yet: an open choice is passed over without being named [9] (not proven by a test)
- Example: a repository already uses a web framework at version 4, so the design keeps it and cites its official page. "Cancel an appointment" gets one row, and its refusal "the visit has started" maps to one code. The entry of an appointment says the start and the physiotherapist together are unique, and that no note about health is stored. "Why was a booking refused?" is answered by a log of each refusal with its code.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:7
- [2] code: garura:core/components/skills/author-tech-design/SKILL.md:23-30
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/design-technology-architecture/capability.md:16
- [4] code: garura:core/components/skills/author-tech-design/SKILL.md:36-45
- [5] code: garura:core/components/skills/author-tech-design/SKILL.md:33-35
- [6] code: garura:core/components/skills/author-tech-design/SKILL.md:50-53
- [7] document: garura:core/components/commands/design-tech/reference/ice.md:53
- [8] code: garura:core/components/skills/author-tech-design/SKILL.md:46-49
- [9] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/design-technology-architecture/capability.md:4
- [10] person: answers-c4-q5-2026-12-16.md:1
- [11] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:250-329
- [12] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:415-425
- [13] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:427-432
- [14] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:356-413
- [15] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:262-269
- [16] document: garura:core/components/commands/design-tech/reference/ice.md:44
- [17] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:434-442
- [18] person: statement-2026-12-25.md:14
- [19] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/design-technology-architecture/capability.md:10
- [20] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:301-306
- [21] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:307-321
- [22] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:251-299
- [23] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:323-326
- [24] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:236-241
- [25] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:143-157
- [26] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:334-353
- [27] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:444-449
- [28] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:354-357
- [29] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:359-361
- [30] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:363-370

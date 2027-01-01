# Decision records

One line for each record. A record that stands has its file here, and its own **Status:**
line is the source of truth. A retired record was replaced in full and deleted; git history
keeps it. Written by `adr.py index`: do not edit by hand.

## Standing

| ADR | Title | Status |
|-----|-------|--------|
| [001](001-three-layer-hierarchy.md) | Three-Layer Hierarchy (L2 → L1 → Skills) | (not recorded); amended in part by 074 |
| [002](002-l1-checkpoint-model.md) | L1 Checkpoint Model | (not recorded) |
| [004](004-agent-naming.md) | Agent Naming Convention | (not recorded) |
| [005](005-skills-as-capabilities.md) | Skills as Learned Capabilities | (not recorded); amended in part by 065 |
| [008](008-issue-centric-stm-and-nwwi.md) | Issue-Centric STM Structure and NWWI Principle | (not recorded) |
| [009](009-skill-ltm-organizational-knowledge.md) | Skill LTM Reads for Organizational Knowledge | (not recorded); amended in part by 035, 039 |
| [010](010-stm-archival.md) | STM Archival with Year-Month Bucketing | (not recorded) |
| [011](011-stm-as-inter-skill-data-transport.md) | STM as Inter-Skill Data Transport (Phoenix Architecture) | (not recorded) |
| [012](012-evidence-self-commit.md) | Evidence Self-Commit in Plays | (not recorded) |
| [014](014-three-axis-project-profiling.md) | Three-Axis Project Profiling Model | (not recorded) |
| [015](015-ltm-resolution-protocol.md) | LTM Resolution Protocol and Learning Play | Accepted; superseded in part by 035 |
| [016](016-agent-json-contract.md) | Agent JSON Contract | Accepted; amended in part by 035, 074 |
| [017](017-folder-whitelist.md) | `.garura/` Folder Whitelist and Play Terminology Cleanup | Accepted; amended in part by 035, 038, 039, 040, 049, 050, 069 |
| [019](019-epic-persistence-keep-delivered.md) | Epics Are Kept When Delivered, Not Deleted | Accepted; superseded in part by 048 |
| [020](020-advisory-play-self-clean.md) | Advisory, Position-None Plays Self-Clean Their Working Files | Accepted; amended in part by 051 |
| [021](021-status-resume-vs-evidence.md) | Status/Resume and Evidence Are Separate Mechanics | Accepted |
| [022](022-surface-contract.md) | Surface Contract: Declared at Cut, Enforced Downstream | Accepted; amended in part by 048, 051 |
| [025](025-level-3-redefined-skeleton-and-loop.md) | Level 3 Redefined — Deterministic Skeleton, Goal-Loop Interior | Accepted; amended in part by 030, 074 |
| [026](026-direct-to-model-writes.md) | Model-Writing Plays Edit the Product Model Directly | Accepted; amended in part by 031, 032, 043, 044, 062, 065, 069, 075 |
| [027](027-ice-model-pcam-design.md) | ICE Is the IDSD Model; PCAM Is the Design That Drives It | Accepted; amended in part by 074, 075 |
| [030](030-plan-mode.md) | Plan Mode: Every Change Works From a Plan on Disk | Accepted; amended in part by 032, 073 |
| [031](031-business-intent-and-ice.md) | Business Intent and ICE: Two Levels, Written Freely, Worked Only When Confirmed | Accepted; amended in part by 032, 033, 043, 047, 048, 075 |
| [033](033-approval-in-the-product-model.md) | Approval Is Part of the Product Model, and Agents Work Only on Approved Pieces | Accepted; amended in part by 043, 047, 053, 069, 075 |
| [034](034-plays-answer-from-memory-inside-a-drive.md) | Inside a Drive, a Play Answers From Memory and Asks Only When Memory Holds Nothing | Accepted; amended in part by 035, 036, 039, 041 |
| [035](035-agents-work-only-from-memory.md) | Agents Work Only From Memory: Three Tiers, One Memory Tool, and a Memory Update Before Anything From Outside | Accepted; amended in part by 036, 037, 038, 039, 050, 054, 076 |
| [036](036-approved-answer-lands-in-short-term-memory.md) | An Approved Researched Answer Lands in the Current Issue's Short-Term Memory, and Memory and ADRs Are Reviewed in the Review Tool | Accepted; superseded in part by 039; amended in part by 037, 069 |
| [037](037-agent-decisions-keep-a-trace-and-the-review-tool-has-five-sections.md) | Every Agent Decision Keeps a Trace of the Memory It Rested On, and the Review Tool Has Five Sections | Accepted; amended in part by 069, 078 |
| [038](038-install-brings-no-memory.md) | The Install Brings No Memory: the Memory Tool Lives in the Project and Fetches Phoenix Memory on First Use | Accepted; amended in part by 039, 066, 076 |
| [039](039-memory-writes-go-to-short-term-memory-plays-read-no-memory.md) | Every Memory Write Goes to Short-Term Memory, a Play Reads No Memory, and the Memory Tool Reads Phoenix Memory Without Copying It | Accepted; amended in part by 040, 041, 042, 054, 055, 059, 074, 076 |
| [040](040-config-source-is-core-config-yaml.md) | The Config's Source Is core/config.yaml; a Project's .garura/core/config.yaml Is the Installed Copy | Accepted |
| [046](046-one-naming-standard-for-every-harness-part.md) | One Naming Standard for Every Harness Part: Verb First, One Meaning per Verb, Loops Named complete-<phase>, No Tool Built-ins | Accepted; superseded in part by 066; amended in part by 048, 059, 073 |
| [048](048-the-product-model-and-the-work-are-two-layers.md) | The Product Model and the Work Are Two Layers Joined by the Plan: Functionality Becomes Feature, a Slice Is in the Model, and an Epic Is a Work Item That Delivers One Slice | Accepted; superseded in part by 049; amended in part by 051, 056, 067, 068, 069, 072 |
| [050](050-the-retired-intent-epic-pipeline-is-deleted.md) | The Retired Intent-Epic Pipeline Is Deleted, Not Archived | Accepted; amended in part by 054 |
| [051](051-the-next-play-is-dropped-the-plan-is-the-work-list.md) | The /next Play Is Dropped; the Plan Is the Work List | Accepted |
| [053](053-shape-scope-and-shape-roadmap-are-dropped.md) | /shape-scope and /shape-roadmap Are Dropped; the Shaping Loop Does Their Jobs | Accepted; amended in part by 066 |
| [054](054-the-last-deprecated-parts-are-deleted-and-the-asking-rule-is-a-shared-skill-file.md) | The Last Deprecated Parts Are Deleted, and the Rule for Asking a Person Is a Shared Skill File, Not Memory | Accepted |
| [055](055-installed-parts-read-only-installed-files.md) | Installed Parts Read Only Installed Files, Because Garura's Source Is Precompiled Code | Accepted; amended in part by 072, 076 |
| [065](065-the-models-index-is-changed-through-two-skills-the-model-never-names-a-plan-and-only-tools-know-the-tracker.md) | The Model's Index Is Changed Through Two Skills, a Person May Approve Deleting a Plan, the Model Never Names a Plan, and Only Tools Know the Tracker | Accepted; amended in part by 069, 072 |
| [066](066-names-say-who-does-the-work-five-roles-own-the-verbs.md) | Names Say Who Does the Work: Five Roles Own the Verbs, Loops Are Named loop-<from>-<to>, and a Name May Start With a Tool's Command | Accepted; amended in part by 072, 073 |
| [071](071-the-refactor-work-play-is-dropped-refactoring-is-the-tidy-step-of-build-work-and-fix-work.md) | The /refactor-work Play Is Dropped; Refactoring Is the Tidy Step of /build-work and /fix-work | Accepted |
| [072](072-garura-is-one-edition-of-eleven-commands-and-the-product-management-version-is-removed.md) | Garura Is One Edition of Eleven Commands, and the Heavier Product-Management Version Is Removed | Accepted |
| [073](073-the-eleven-commands-are-named-verb-object-one-for-each-step-of-doneness.md) | The Eleven Commands Are Named Verb-Object, One for Each Step of Doneness | Accepted |
| [074](074-a-command-is-a-hand-written-skill-with-its-own-ice-and-a-check-and-there-is-no-compiler.md) | A Command Is a Hand-Written Skill With Its Own ICE and a Check, and There Is No Compiler | Accepted; amended in part by 078, 079 |
| [075](075-the-product-model-takes-the-idsd-v4-shape-with-ice-inside-each-feature-page.md) | The Product Model Takes the IDSD v4 Shape, With the ICE Inside Each Feature Page | Accepted |
| [076](076-memory-is-renamed-context-and-is-still-read-only-through-its-tool.md) | Memory Is Renamed Context, and Is Still Read Only Through Its Tool | Accepted |
| [077](077-engineering-practice-is-kept-as-context-pages-in-garuras-own-words.md) | Engineering Practice Is Kept as Context Pages in Garura's Own Words | Accepted |
| [078](078-how-much-a-run-checks-and-writes-down-is-a-setting.md) | How Much a Run Checks and Writes Down Is a Setting | Accepted; amended in part by 085 |
| [079](079-a-command-holds-the-workflow-and-a-sub-agent-does-the-work-of-its-role.md) | A Command Holds the Workflow, and a Sub-Agent Does the Work of Its Role | Accepted; amended in part by 080 |
| [080](080-a-command-never-calls-another-command.md) | A Command Never Calls Another Command | Accepted; amended in part by 089 |
| [081](081-two-side-panels-stand-beside-the-commands-and-one-session-runs-a-projects-work.md) | Two Side Panels Stand Beside the Commands, and One Session Runs a Project's Work | Accepted; amended in part by 084 |
| [082](082-issues-may-live-on-another-tracker-and-each-write-there-is-seen-first.md) | Issues May Live on Another Tracker Than the Pull Requests, and Each Write There Is Seen First | Proposed |
| [083](083-garuras-home-and-the-teams-code-may-be-apart-and-an-executor-is-one-issue-in-one-repository.md) | Garura's Home and the Team's Code May Be Apart, and an Executor Is One Issue in One Repository | Accepted |
| [084](084-an-executor-finishes-its-own-work-and-the-orchestrator-only-orchestrates.md) | An Executor Finishes Its Own Work, and the Orchestrator Only Orchestrates | Accepted |
| [085](085-a-person-approves-one-analysis-of-a-change-in-seven-parts-before-anything-is-built.md) | A Person Approves One Analysis of a Change, in Seven Parts, Before Anything Is Built | Accepted; amended in part by 086 |
| [086](086-the-product-manager-hands-over-a-short-page-of-what-changes-in-the-product-model.md) | The Product Manager Hands Over a Short Page of What Changes in the Product Model | Accepted; amended in part by 087 |
| [087](087-the-page-to-approve-says-why-and-shows-every-changed-line-in-the-tree-of-the-product-model.md) | The Page to Approve Says Why, and Shows Every Changed Line in the Tree of the Product Model | Accepted |
| [088](088-one-yes-to-the-page-with-the-tree-also-confirms-its-features.md) | One Yes to the Page With the Tree Also Confirms Its Features | Accepted |
| [089](089-learn-work-leaves-the-product-model-alone.md) | /learn-work Teaches the Project's Context Only, and Leaves the Product Model Alone | Accepted |
| [090](090-learn-work-finds-the-gaps-in-the-project-context.md) | /learn-work Finds What the Project's Context Does Not Say Yet, and the Tech Lead Does It | Proposed |

## Retired

| ADR | Title | Status |
|-----|-------|--------|
| 003 | Guardian Approval Model | Retired, replaced by ADR 029; deleted in the commit of #1119 |
| 006 | Naming Conventions | Retired, replaced by ADR 046; deleted in the commit of #1119 |
| 007 | Skill-Local References with Deployment Sync | Retired, replaced by ADR 009; deleted in the commit of #1119 |
| 013 | Play Maturity Model — From Compiled Intents to Dark Factories | Retired, replaced by ADR 074; deleted in the commit of #1119 |
| 018 | Core Pipeline Play Rename to Short Invocation Names | Retired, replaced by ADR 046; deleted in the commit of #1119 |
| 023 | Execution Is Three Trinities: Epics, Defects, Amendments | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 024 | The Amendment: An Append-Only Change Record Below the Epic | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 028 | The Agentic Lifecycle Is Five Loops | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 029 | Drives: A Run of Plays That Ends in a Score or a Fail | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 032 | A Drive Ends With a Review of Its Outcome, in an Intent Review Tool and a Product Review Tool | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 041 | A Drive Runs Its Plays in Rounds, Owns the Questions No Play Can Answer, and Builds the Missing Memory Before It Asks | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 042 | A Drive Finds, Builds and Reviews the Knowledge It Lacks, and Briefs the Person Instead of Asking | Retired, replaced by ADR 059; deleted in the commit of #1119 |
| 043 | The Kickoff Drive's Plays Read the Prototype on Their Own, Any Node Is Written Without Its Parent, and the Drive Connects the Nodes and Closes the Loop | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 044 | The Shared Drive Run Owns the Steps Between Plays, and Inside a Drive the Gap-Closing Script May Write Shared Model Files | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 045 | A Drive Is Now Called a Loop, a Loop Is Always Named in Full, and the Five Loops Are Discovery, Slice, Execute, Ship and Learn | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 047 | The Agent Intent (ICE) Is Its Own Node: One for Each Capability and Each Functionality, in Three Parts, With a Three-Answer Ready Check | Retired, replaced by ADR 075; deleted in the commit of #1119 |
| 049 | A Slice Is Shaped, Then Planned, Then Given Its Eval: One Plan for Each Business Intent, the Eval Kept in the Plan's Folder, and No Failure Condition Reaches the Builder | Retired, replaced by ADR 069; deleted in the commit of #1119 |
| 052 | /shape-slice Writes the Slice's Hidden File and Proposes a Thin ICE, the Plan Play Only Plans, and a Thin ICE Is Partly Ready | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 056 | An Epic and a Story Are Marked by Their Issue Type, With No Label | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 057 | A Slice's Eval Is Plain-Text Gherkin, One File for Each Story and One for the Slice, That Runs With No Agent and Is Not Encrypted | Retired, replaced by ADR 069; deleted in the commit of #1119 |
| 058 | An Edit the Person Approves May Change a Slice in Progress, and Its Brief Names the Epic as Out of Date | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 059 | The Discovery Loop's Knowledge Step Is One Step Run by One Agent, the Three Knowledge Plays Are Removed, and the Memory That Taught Them Is Corrected | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 060 | A Plan's Branch Merges Into Main When the Plan Pauses, Even With Issues Still Open | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 061 | A Plan's Branch Is Cut by the Play That Starts the Plan's Work, Main First, Through One Shared Script | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 062 | /update-plan Writes the Product Model Only After "Approved", and May Add a Feature to a Slice in Progress | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 063 | /shape-plan Makes a Business Intent's One Plan Once; a Plan That Exists Is Changed Only by /update-plan | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 064 | An Item's Status in a Plan Follows Its Own Issue, With No Roll-Ups | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 067 | When No Plan File Marks a Feature's Story, a Play Finds It by the Issue the Product Model Names, and Never by Its Title | Retired, replaced by ADR 068; deleted in the commit of #1119 |
| 068 | Each Product Feature Has One Feature Issue That Names It and Holds Its Scope of Work, and No Feature in the Model Carries an Issue Number | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 069 | The Plan Is Where the Product Model Meets the Work: the Model Knows No Plan, No Tracker and No Decision Record, One Epic and One Eval for Each Plan, and a Done Plan Lands on Main Only When Its Eval Passes | Retired, replaced by ADR 072; deleted in the commit of #1119 |
| 070 | Each Feature in the Product Model Records Its Own State, and Plays Read "Built" From the Model | Retired, replaced by ADR 075; deleted in the commit of #1119 |

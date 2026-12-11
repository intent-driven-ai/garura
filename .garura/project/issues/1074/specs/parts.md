# build-work — the parts it needs (step 3 of /build-play, #1074)

The play orchestrates. Agents gather context through the memory tool and check what came back. Skills do the work.
Scripts do every fixed check. Every hand-off is a JSON contract over files on disk.

## Agents (3 domain agents; budget is 5)

| Agent | Job in /build-work | State today | Change needed |
|---|---|---|---|
| tech-designer | Collects each story's context from its guidance through the memory tool (C3); has `author-work-design` write the design; checks it before the stop (C4, C5) | exists | add `author-work-design` to its skills; a build-work contract: in = the builder's part of each item; out = context files + the design; never the test writer's part |
| test-engineer | Finds the project's test tool and how its tests are written, through memory; has `author-failing-tests` write the tests (C7). Runs on the test model | stale | rewrite for this one job; it never sees the builder's code, an eval or the hidden file. Its old jobs (blast radius, baseline tests) return with /refactor-work's rebuild |
| code-builder | Has `author-code` write and tidy the code (C9, C10) and `author-usage-guide` add the guide's steps (C11) | exists | new input contract: the design + the builder's part + the names of the results still failing; its "no non-code files" rule allows the one usage guide |

No agent for the done check: every Done means clause is a script's record, and the scripts are not the builder
(C14). result-checker stays a loop-only agent.

## Skills

| Skill | Does | State |
|---|---|---|
| author-work-design | writes the design of every story, chore and spike: technical part as diagrams, surface part as the screen design setting says, sample code when the setting is on, each choice with its source and the other ways weighed, gaps named | new (reads author-lld only for parts worth keeping) |
| author-failing-tests | writes at least one test per expectation, or a line why not, in the project's own test tool, from the test writer's part and the design's interfaces | new |
| author-code | writes all the code from the design and the builder's part, in its own order; later tidies without changing what the code does; writes a departure record when the design cannot hold | new |
| author-usage-guide | adds the built work's part to the slice's one guide, with the real names the build made; never a test result or expected result | new |

Not used and left stale: author-build-plan, author-steelman-evals, author-acceptance-scenarios,
author-verification-scenarios, author-baseline-tests, scan-test-harness, scan-test-surface, check-generated-tests.

## Scripts (in the play's scripts/ folder)

Copied unchanged from build-play's references: preflight.py, session_stamp.py, check_stop_condition.py,
platform_adapter.py.

| Script | Does | For |
|---|---|---|
| find_item.py | finds the named ID in the plan files (plan tool's loader); a plain message when no plan holds it | C1, S10 |
| gather_tree.py | takes the item and everything under it from the plan file's tree and marks; reads each item's text and status through the platform adapter (the `trackers.work` setting); splits each story into the builder's part and the test writer's part | C2 |
| check_tree.py | the tree equals the plan file's tree under the item; the builder's part holds no expectation and names no ICE page, eval, hidden file or evals folder → tree-check.json | D1, F1, F2 |
| check_context.py | each context part has a source; open parts carry no default; nothing the Never read line names | F3 |
| check_design.py | every item has a technical part with a diagram and a surface part or a reason; each choice names a source; no test, expectation or eval in it | F4, F5 |
| design_gate.py | reads the gate key `gates.plays.build-work`; records the technical lead's answer or a recorded skip → design-gate.json | D2, C6, F6 |
| run_check.py | the separate check: runs the project's test command, records each test's pass or fail, each test file's fingerprint, and the tests sent back to the test writer | C8, C10 |
| check_tests.py | every expectation has a test or a reason; every test failed at its first run and passed at its last; the project's earlier tests still pass; no fingerprint changed → test-check.json | D3, F7, F8, F9, F10 |
| check_builder_inputs.py | nothing in the builder's contracts names a test, the test writer's part, an eval, the hidden file or the evals folder → builder-inputs-check.json | D4, F2 |
| check_session_reads.py | reads the build session's record and flags each read of the evals folder or a test file; never stops the build | C12, F12 |
| check_guide.py | each built story has steps in the slice's one guide, in its home plan's guides folder; no test result or expected result → guide-check.json | D5, F11 |
| check_guard.py | no work item, plan file, status or model page changed, and no commit was made → guard-report.json | D6, F13 |

## Settings (in core/config.yaml)

| Setting | Value | Why |
|---|---|---|
| `gates.plays.build-work` | on (today: off) | your 2A |
| `build-work.test-model` | sonnet (the builder runs on opus); decided 2026-12-11, option A | C7, C8 |
| `build-work.tries` | 3 | C9: tries the builder gets before an expected result goes back |
| `build-work.sample-code` | off | C4 |
| `build-work.screen-design` | wireframes in Markdown | C4 |
| `build-work.design-style` | Mermaid diagrams | C4 |

## Workflow shape

Structure A (full checkpoint): one stop, the design confirmation, and stops only for a departure from the design or a
result that still fails after the tries. Position: start (start-work at the head, no end sequence).

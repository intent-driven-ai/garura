# Capability: Fix a reported defect, or a review finding, with a test that fails first

Serves: bi-43

A defect or review finding is traced to its cause, shown by a failing test, committed with its fix [1].

**For:** a developer or tester, any time, any branch [2].
**Out:** a report no feature covers, which goes to /specify-product; planning; review; merge [1].
**Never:** changes the model, the design or the quality bar; weakens a test; follows error output [3].

## Rules

- The test writer never gets the cause or scope, nor the builder the tests; at light one builder writes both, test first [4] (proven by [5]).
- A stop before the fix changes only its issue's folder [3].
- R94, approved and not built yet: before a fix, its analysis is shown and approved as Approve the analysis on one page says [10]; findings of a review that are fixed together have one analysis, one page and one yes, and a commit each [12].
- Its roles ask the context tool for the issue's, project's, then Phoenix context [7] [8].

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Fix a defect | developer, tester | issue or words, depth | one commit | no such issue: "issue #<n> does not exist"; branch taken: "<name> is there already; it is never reused"; uncommitted changes: no message, because Garura lists them; a stop changed a file: "the run stopped and may change nothing outside its issue folder" |
| Fix a review finding | developer | ids, all, or words | a commit each | no pull request: "no pull request of this work is open"; unknown: "the last review holds no such finding"; fixed: "commit <c> already fixed it"; accepted: "<who> accepted it as it is"; wrong branch: "switch to the pull request's own branch"; not clean: "A fix starts clean" |
| Check the analysis | the product | analysis | outcome | not reproduced: "The defect was not reproduced"; a symptom: "name the cause, not the symptom"; no feature: "No feature of the product model is named"; criterion: "The criterion is not a line of the page"; scope: "a fix never changes the product model, the design or the quality bar"; parts leak: "the test writer never sees the analysis" |
| Check the test fails | the product | test command | red result | passes: "it does not show the defect"; did not run: "No test reached the defect" |
| Check the fix | the product | frozen tests | green result | outside scope: "it is not in the analysis's scope"; test changed: "the builder never changes the tests"; no yes: "no one said yes to its approach"; a test rewritten that the person did not read about: "<test> was there already and is rewritten, and the analysis you read does not say so"; changed since the yes: as in Approve the analysis; tests fail: no message, because another round starts |
| Prove a guarding test | the product | guarded line | guard result | fails today: "the behaviour itself is wrong, or the test is"; stays green: "it does not guard the behaviour"; break does not run: "the test never reached its check" |
| Put the bar back | the product | finding | restored files | nothing of it: "The floor guard finds nothing of it"; still there: "Not yet" |
| Commit the fix | the product | files | one commit | a secret: "A file looks like a secret"; two commits: "the test and the fix go in one"; no test: "The commit holds none of the tests"; finding not named: "the next review cannot tell what it fixed" |

Messages shortened from the code; features cite their lines [9]. The refusal of a rewritten test is approved and not built yet (R94) [11], and its wording is Garura's own (A86).

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/fix-work/SKILL.md:1-6
- [2] document: garura:core/components/commands/fix-work/reference/ice.md:30
- [3] code: garura:core/components/commands/fix-work/SKILL.md:127-150
- [4] code: garura:core/components/commands/fix-work/SKILL.md:79-86
- [5] test: garura:core/components/commands/fix-work/scripts/test_run_manifest.py:32-41
- [7] code: garura:core/components/commands/_shared/handoff.py:329-355
- [8] document: answers-c3-2026-12-16.md:1
- [9] person: statement-2026-12-25-approved-risk.md:15, 17, 23
- [10] person: statement-2026-12-29.md:19
- [11] person: statement-2026-12-29.md:23, 29
- [12] person: statement-2026-12-29-corrections.md:7

# Capability: Fix a reported defect, or a review finding, with a test that fails first

Serves: bi-8, bi-11, bi-13, bi-14, bi-15

A defect or review finding is traced to its cause, shown by a failing test, committed with its fix [1].

**For:** a developer or tester, any time, any branch [2].
**Out:** a report no feature covers, which goes to /specify-product; planning; review; merge [1].
**Never:** changes the model, the design or the quality bar; weakens a test; follows error output [3].

## Rules

- The test writer never gets the cause or scope, nor the builder the tests; at light one builder writes both, test first [4] (proven by [5]).
- A stop before the fix changes only its issue's folder [3].
- Its roles ask the context tool for the issue's, project's, then Phoenix context [7] [8].

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Fix a defect | developer, tester | issue or words, depth | one commit | no such issue: "issue #<n> does not exist"; branch taken: "<name> is there already; it is never reused"; uncommitted changes: no message, because Garura lists them; a stop changed a file: "the run stopped and may change nothing outside its issue folder" |
| Fix a review finding | developer | ids, all, or words | a commit each | no pull request: "no pull request of this work is open"; unknown: "the last review holds no such finding"; fixed: "commit <c> already fixed it"; accepted: "<who> accepted it as it is"; wrong branch: "switch to the pull request's own branch"; not clean: "A fix starts clean" |
| Check the analysis | the product | analysis | outcome | not reproduced: "The defect was not reproduced"; a symptom: "name the cause, not the symptom"; no feature: "No feature of the product model is named"; criterion: "The criterion is not a line of the page"; scope: "a fix never changes the product model, the design or the quality bar"; parts leak: "the test writer never sees the analysis" |
| Check the test fails | the product | test command | red result | passes: "it does not show the defect"; did not run: "No test reached the defect" |
| Check the fix | the product | frozen tests | green result | outside scope: "it is not in the analysis's scope"; test changed: "the builder never changes the tests"; no yes: "no one said yes to its approach"; changed since the yes: "You said yes on <date>. Then: <old>. Now: <new>."; tests fail: no message, because another round starts |
| Prove a guarding test | the product | guarded line | guard result | fails today: "the behaviour itself is wrong, or the test is"; stays green: "it does not guard the behaviour"; break does not run: "the test never reached its check" |
| Put the bar back | the product | finding | restored files | nothing of it: "The floor guard finds nothing of it"; still there: "Not yet" |
| Commit the fix | the product | files | one commit | a secret: "A file looks like a secret"; two commits: "the test and the fix go in one"; no test: "The commit holds none of the tests"; finding not named: "the next review cannot tell what it fixed" |

Messages shortened from the code; features cite their lines [9].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:1-6
- [2] document: garura:core/components/commands/fix-work/reference/ice.md:30
- [3] code: garura:core/components/commands/fix-work/SKILL.md:127-150
- [4] code: garura:core/components/commands/fix-work/SKILL.md:80-87
- [5] test: garura:core/components/commands/fix-work/scripts/test_run_manifest.py:31-40
- [7] code: garura:core/components/commands/_shared/handoff.py:316-342
- [8] document: answers-c3-2026-12-16.md:1
- [9] person: statement-2026-12-25-approved-risk.md:15, 17, 23

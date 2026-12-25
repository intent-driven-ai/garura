# Capability: Turn the features a person wants to work on into one issue and its plan

Serves: bi-9, bi-10

A feature a person wants worked on becomes one issue, planned here; neither the model nor the design does [15].

**For:** a tech lead or developer, after the design [1] [2].
**Out:** code, tests, running the eval [2].
**Never:** changes the model, screens or design (its check fails [3], proven by [4]); overwrites other work's open plan; gives the eval to a planner, reviewer or builder [2].

## Rules

- Each check names every problem to one new agent, once, then stops on what fails [5] [6] (proven by [7]).
- The product: the one named, else the issue's, else the only one [2] (proven by [8]); see D5 [9] [10].
- With code repositories set, the home gets no branch; commits go on the one it is on (A47).
- Its roles ask the context tool for the issue's, the project's, then Phoenix context [11] [12].

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Shape the work | tech lead, developer | features (issue or words), product, depth | issue, branch, plan, eval | no model: "There is no product model yet, so there is nothing to plan. /specify-product comes first."; no design: "There is no technical design yet, so there is nothing to plan from. /design-tech comes first."; the plan still fails its check: "The work still fails its check after one round of fixes, so it stops here for you."; several products and none named: as in Name the product |
| Find the issue | the product | number, branch, or title and summary | the issue | closed: "issue #<n> is closed; name an open issue or none"; missing: "issue #<n> does not exist"; no match and no summary: "no issue matches; a one-paragraph summary is needed to create one"; two equal matches: no message, because Garura asks which |
| Put the work on its branch | the product | its name | the branch | a name outside the rules: "<name> is no branch name of the rules: feature/<n>-<slug> or fix/<n>-<slug>, lower case"; git refuses: "git <step> failed: <why>" |
| Commit the model and the design | the product | uncommitted files | one commit | off the issue's branch: "not on the issue's feature branch; switch to it first"; another file: "uncommitted files outside the product model, the design, the quality bar, the decision records and the run records; commit or set them aside, and run again"; a secret: "<file> looks like a secret: <why>" |
| Plan the tasks | the product | model, design, bar | plan, task list | an open plan of other work: no message, because Garura asks how to go on |
| Write the hidden eval | the product | feature pages, design | the eval | its check still fails: "The hidden eval still fails its check after one round of fixes, so it stops here for you." |
| Approve the plan | tech lead, developer | a yes or change | plan approved | the reply decides nothing: no message, because Garura asks again |

Messages as the code words them [5] [6] [10] [13] [14].

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:1-16
- [2] document: garura:core/components/commands/shape-work/reference/ice.md:5-33
- [3] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:514-520
- [4] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:549-566
- [5] code: garura:core/components/commands/_shared/handoff.py:1259-1279
- [6] code: garura:core/components/commands/shape-work/scripts/hidden_eval.py:124-137
- [7] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:241-265
- [8] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:160-163
- [9] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:624-632
- [10] code: garura:core/components/commands/_shared/places.py:164-215
- [11] code: garura:core/components/commands/_shared/handoff.py:316-342
- [12] code: garura:core/tools/context/context.py:38-42
- [13] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:120-260
- [14] code: garura:core/components/commands/_shared/secret_check.py:120-121
- [15] document: answers-c4-2026-12-16.md:1

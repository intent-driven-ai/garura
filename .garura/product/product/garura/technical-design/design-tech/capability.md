# Capability: Choose the technical design, the quality bar and the hard-to-undo decisions

Serves: bi-6, bi-7, bi-8

**For:** a tech lead or developer, after the product model: the technical design, the quality bar, and a decision record for each of at most four hard-to-undo choices [1] [2].
**Out:** the task list, which the next command cuts; any code [2] [3].
**Never:** changes the product model; accepts a record, or uses an answer from the model or the web, before a person's yes [2].

## Rules

- A run that changed any file of the product model fails its check [4] (proven by [5]).
- The work belongs to the product the run is on, in that product's own folder of designs [2] [6].
- The check's problems all go to one new tech lead, once in a run; then the run stops and shows what fails [7] (proven by [8]).
- Nothing a person or builder reads names a context part's internal id [4] (proven by [9]).
- Its roles read what they must know through the context tool, from the issue, the project, then the organisation (Phoenix context) [11] [12].
- A missing architecture choice stops nothing: the design comes from what the context tool gives back, and needs approval only when it rests on Phoenix context or beyond; its records always do [13] [14].

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Design the build | tech lead, developer | the product, a depth | the design, the bar, the records | there is no product model yet: "There is no product model yet, so there is nothing to design. /specify-product comes first."; the check still fails after its one round of fixes: as in Specify a product; several products and none named: as in Name the product |
| Choose the stack | the product | the repository, the model | the stack | none |
| Give each action an interface | the product | the Actions tables | the interfaces, the error list | none |
| Store what the product keeps | the product | the things the model keeps | the storage | none |
| Set the quality bar | the product | what the repository has | the quality bar | a bar is already there: no message, because it is followed and left alone |
| Record a hard choice | the product | the choice, its reasons | a decision record, proposed | the record fails its lint: no message, because the tech lead puts it right |
| Accept a record | tech lead, developer | an explicit yes | the record accepted | no person is named: no message, because only a person's yes runs it; the record is not proposed: no message, because only a proposed one is accepted |
| Review the design | the product | the design, the model | findings | none |
| Approve the design | tech lead, developer | an explicit yes | the design approved | the reply decides nothing: no message, because Garura asks again |
| Correct the design | tech lead, developer | what to change | the design, shown again | none |

Messages as the code words them [4] [7] [10].

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/commands/design-tech/SKILL.md:1-16
- [2] document: garura:core/components/commands/design-tech/reference/ice.md:5-29
- [3] code: garura:core/components/commands/design-tech/SKILL.md:103-106
- [4] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:524-568
- [5] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:483-490
- [6] code: garura:core/components/commands/_shared/places.py:6-8
- [7] code: garura:core/components/commands/_shared/handoff.py:1242-1260
- [8] test: garura:core/components/commands/design-tech/scripts/test_run_manifest.py:45-53
- [9] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:436-448
- [10] code: garura:core/components/skills/author-decision/scripts/adr.py:353-363
- [11] code: garura:core/components/commands/_shared/handoff.py:316-342
- [12] code: garura:core/tools/context/context.py:38-42
- [13] document: answers-c4-q5-2026-12-16.md:1
- [14] person: Q6

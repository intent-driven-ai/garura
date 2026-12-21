# Capability: Design the screens and flows

Serves: bi-4, bi-5

**For:** a designer or a product owner. From the product model it designs a flow for every live feature, a short design system and the accessibility floor of each flow, and shows the screens before anyone says yes [1] [2].
**Out:** the technical design and the work plan, which later commands write; picking a framework or building a component [2].
**Never:** changes the product model; draws a screen no live feature needs; counts the screens approved without the person's yes while their stop is on [2] [3].

## Rules

- The product model is fingerprinted when the run starts, and a run that changed any file of it fails its check [4] [11] (proven by [9]).
- How the screens are shown follows the setting for screen flows: text at light, wireframes at standard, designed pages at deep, unless a person set another value; a risky feature at light gets its flow as wireframes [5] [6].
- The check's problems all go to one new UX designer, once in a run; then the run stops [1] [7].
- Every question the model leaves open goes to the questions of the screens with a proposed answer; the UX designer asks the person nothing [8].
- Its roles read what they must know through the context tool, from the issue, the project, then the organisation (Phoenix context) [12] [13] (proven by [14]).

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Design the screens | designer, product owner | the product, a depth | the screens, proposed | there is no product model yet: "There is no product model yet, so there are no screens to design. /specify-product comes first."; the check still fails after its one round of fixes: as in Specify a product |
| Decide there is no screen | the product | the product model | the page that says why | none |
| Draw the screens | the product | the sources of the flows | the pages to open | a source cannot be drawn: no message, because the UX designer puts it right in its one round |
| Review the screens | the product | the sources of the screens, the model | findings | none |
| Approve the screens | designer, product owner | an explicit yes | screens approved, questions settled | the reply decides nothing: no message, because Garura asks again, saying what each choice changes |
| Correct the screens | designer, product owner | what to change | the screens, shown again | none |

Messages as the code words them [4] [7] [10].

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/commands/design-ux/SKILL.md:46-62
- [2] document: garura:core/components/commands/design-ux/reference/ice.md:5-18
- [3] code: garura:core/components/commands/design-ux/SKILL.md:111-116
- [4] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:709-719
- [5] code: garura:core/components/commands/_shared/settings.py:44
- [6] code: garura:core/components/commands/_shared/depth.py:12-15
- [7] code: garura:core/components/commands/_shared/handoff.py:1242-1260
- [8] code: garura:core/components/commands/design-ux/reference/run.yaml:24-25
- [9] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:274-281
- [10] code: garura:core/components/commands/_shared/run_check.py:510-511
- [11] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:437-462
- [12] code: garura:core/components/commands/_shared/handoff.py:316-342
- [13] code: garura:core/tools/context/context.py:38-42
- [14] test: garura:core/tools/context/test_context.py:60-69

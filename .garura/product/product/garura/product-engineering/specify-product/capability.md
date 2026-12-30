# Capability: Specify the product

Serves: bi-38

**For:** a product owner. It turns a brief, plain words, a change of mind, or a product's code, tests and documents into the product model the later commands read [1] [2].
**Out:** screens, technical design and the work plan, which later commands write [2].
**Never:** names a technology; confirms a part without the owner's explicit yes [2].

## Rules

- Every rule, number and limit cites the source line that says it, or carries the tag of an assumption that was there before 2026-12-30 [2] [3] [11].
- Nothing new is assumed, whether the model is written from a brief or from code [10] [11]. When something is needed and neither the owner, the code, the model nor the context tool says it, it is a question to the owner [12].
- An assumption from before 2026-12-30 stays until a change reaches it. Then a source backs it, the owner is asked, or it goes [11].
- The owner is asked only what changes what gets built, and an answer is proposed only when something backs it [10] [11].
- A feature is written only when a source asks for it or a stated need requires it [2] [3].
- The check's problems all go to one new author, once in a pass; then the run stops [4].

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Specify a product | product owner | a brief or plain words | the model, proposed | the check still fails after its one round of fixes: "The work still fails its check after one round of fixes, so it stops here for you." |
| Change the model | product owner | the change | the pages it touches | the check still fails after its one round of fixes: as in Specify a product |
| Name the product | product owner | a name, or none | its own folder | the name is not a product name: "<name> is not a product name: use lower-case letters, digits and hyphens, such as <a name>."; several products and none named: "This repository holds the products <names>: name the one the work is on, as the first word of the command, such as /design-tech <a product>."; the model sits directly in the product place: "This repository's product model sits directly in <the place>, not in a folder of its own: run the Garura install, which moves it into one." |
| Answer a page | product owner | their words | questions settled | the reply decides nothing: no message, because Garura asks again, saying what each choice changes; a question that is not on the page: "the page of <capability> has no <question>"; a capability the map does not hold: "the map has no <capability>" |
| Confirm the model | product owner | an explicit yes, with it a no to a feature and the reason [13] | parts confirmed | the reply decides nothing: no message, because Garura asks again, saying what each choice changes; a feature is refused with no reason: no message, because Garura asks for the reason and records nothing before it has one |
| Correct the model | product owner | what is wrong | pages corrected | a part is dropped with no reason: no message, because the author passes on the owner's reason |
| Map a product that exists | product owner | repositories, documents | the map | the check still fails after its one round of fixes: as in Specify a product |
| Write a capability from code | the product | one mapped capability | its pages | the check still fails after its one round of fixes: as in Specify a product |
| Review the model | the product | the model | findings | none |
| Name drifted pages | product owner | the product | changed pages | none |

Messages as the code words them [4] [5] [6] [7] [8] [9].

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/specify-product/SKILL.md:1-6
- [2] document: garura:core/components/commands/specify-product/reference/ice.md:5-24
- [3] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:17-74
- [4] code: garura:core/components/commands/_shared/handoff.py:1427-1444
- [5] code: garura:core/components/commands/_shared/run_check.py:388-415
- [6] code: garura:core/components/commands/_shared/places.py:183-188
- [7] code: garura:core/components/commands/_shared/run_check.py:626-627
- [8] code: garura:core/components/commands/specify-product/scripts/from_code.py:1063-1101
- [9] code: garura:core/components/commands/specify-product/scripts/set_stage.py:69-70
- [10] person: statement-2026-12-30-design.md:14
- [11] person: statement-2026-12-30-design.md:18
- [12] person: issue-1282.md:35
- [13] person: issue-1283.md:15

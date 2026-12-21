# A builder starts from the design without asking

**Outcome:** Before any task is cut, the product has one technical design that names what it is built with, how each thing it keeps is stored, an interface for every action and one error code for every refusal, so a builder starts without a second question [1] [2].
**Why:** The product model says what the product must do, never how it is built; a builder who gets no design invents its own answer [1] [3].
**Asked by:** a tech lead or a developer [4]
**Proof it is met:**
- Every live action of the product model has an interface and every refusal exactly one error code from the one list, and the check refuses a design where one does not [5] [6].
**Must not:** change the product model, write code or a task list, or argue the technology the repository already uses [7].
**Stage:** confirmed - 2026-12-21
**Source:** [1], [2], [3], [4], [5], [6], [7]

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] document: garura:core/components/commands/design-tech/reference/ice.md:5-7
- [2] code: garura:core/components/commands/design-tech/SKILL.md:1-6
- [3] code: garura:core/components/skills/author-tech-design/SKILL.md:10-11
- [4] document: garura:core/components/commands/design-tech/reference/ice.md:28-29
- [5] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:364-421
- [6] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:250-298
- [7] document: garura:core/components/commands/design-tech/reference/ice.md:9-16

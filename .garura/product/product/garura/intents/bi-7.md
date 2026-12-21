# A hard-to-undo choice holds only on a person's yes

**Outcome:** Each choice that is hard to undo is written down with why it was made and what lost, and holds only once a person said yes to it, so nobody argues it again later and no agent quietly reverses it [1] [2].
**Why:** A choice that is expensive to reverse binds every later builder, so a person, not an agent, makes it final [1] [3].
**Asked by:** a tech lead or a developer [4]
**Proof it is met:**
- Every accepted decision record names the person who accepted it and the date, and the script refuses to accept a record with no person named or one that is not proposed [5] [6].
**Must not:** write a record as accepted, or use an answer from the model or the web, before a person said yes [7].
**Stage:** confirmed - 2026-12-21
**Source:** [1], [2], [3], [4], [5], [6], [7]

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/skills/author-decision/SKILL.md:10-17
- [2] document: garura:core/components/commands/design-tech/reference/ice.md:41
- [3] code: garura:core/components/agents/tech-lead.md:66
- [4] document: garura:core/components/commands/design-tech/reference/ice.md:28-29
- [5] code: garura:core/components/skills/author-decision/scripts/adr.py:353-384
- [6] test: garura:core/components/skills/author-decision/scripts/test_adr.py:265-279
- [7] document: garura:core/components/commands/design-tech/reference/ice.md:22

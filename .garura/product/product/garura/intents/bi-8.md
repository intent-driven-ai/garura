# Good enough to ship is a check, not a wish

**Outcome:** The project's quality bar is written down once, with numbers someone chose and, for each one enforced, the tool and the exact command that gives the verdict, so the later steps run it near the work [1] [2].
**Why:** Agents write more code than a person reads, so good enough to ship has to live in checks that run near the work [1].
**Asked by:** a tech lead or a developer [3]
**Proof it is met:**
- Every enforced row of the bar names the command that gives its verdict, every exception an owner and an expiry date, and the check refuses a bar where one does not [4] [5].
**Must not:** weaken a bar that is there, or change it unless someone asked [6].
**Stage:** confirmed - 2026-12-21
**Source:** [1], [2], [3], [4], [5], [6]

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/skills/author-quality-floor/SKILL.md:10-13
- [2] code: garura:core/components/commands/_shared/constraints.py:1-6
- [3] document: garura:core/components/commands/design-tech/reference/ice.md:28-29
- [4] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:495-522
- [5] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:449-464
- [6] code: garura:core/components/skills/author-quality-floor/SKILL.md:174-178

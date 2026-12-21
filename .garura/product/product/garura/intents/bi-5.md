# A builder builds each screen without asking

**Outcome:** Each screen says what it is for, what stands on it, its empty, loading, error and success states and where each refusal shows, so a builder builds the interface without asking how a screen behaves [1].
**Why:** The screens are what a builder follows for every live feature [1].
**Asked by:** a product owner [2]
**Proof it is met:**
- Every screen of every flow has its four states, and every refusal of a live feature is named in a state by its row of the Actions table; the check refuses a design where one is not [3] [4].
**Must not:** word a refusal again on a screen, or name a technology or build a component [5].
**Stage:** confirmed - 2026-12-21
**Source:** [1], [2], [3], [4], [5]

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] document: garura:core/components/commands/design-ux/reference/ice.md:5-8
- [2] document: garura:core/components/commands/design-ux/reference/ice.md:31
- [3] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:301-346
- [4] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:466-502
- [5] document: garura:core/components/commands/design-ux/reference/ice.md:14-22

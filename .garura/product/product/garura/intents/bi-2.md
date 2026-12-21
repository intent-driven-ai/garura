# A change of mind reaches every page

**Outcome:** When the owner changes a decision, every page it touches says the new rule, and no live page still says the old one [1] [2].
**Why:** Without it, a builder was still told to charge a fee that the change had dropped [3].
**Asked by:** a product owner [4]
**Proof it is met:**
- After a change, the check finds the replaced rule's words on none of the live pages [5].
**Must not:** hold a decision the owner stated open as a question [1].
**Stage:** confirmed - 2026-12-21
**Source:** [1], [2], [3], [4], [5]

## Sources
- Checked against: garura 025280d38acb23c0ac5fc551b6cdb2e9e61ebd1e
- [1] document: garura:core/components/commands/specify-product/reference/ice.md:10
- [2] document: garura:README.md:140
- [3] document: garura:docs/adr/075-the-product-model-takes-the-idsd-v4-shape-with-ice-inside-each-feature-page.md:19
- [4] document: garura:core/components/commands/specify-product/reference/ice.md:26
- [5] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:26-29

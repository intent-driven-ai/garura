# A product that exists gets its model from its code

**Outcome:** The model of a product that exists says what the product does today, each claim citing the test, code or document line behind it, and every place where the code and a document disagree goes to the owner [1].
**Why:** A product that exists has no model the commands can read; Garura's own had none, so its work was tracked in issues and decision records instead [2].
**Asked by:** a product owner [3]
**Proof it is met:**
- Every rule and acceptance criterion of every page cites a line that is there, at the commit its page records, and the check refuses a page where one does not [4].
**Must not:** state as built what only a document asks for, or write a suspected defect as fixed [1].
**Stage:** confirmed - 2026-12-21
**Source:** [1], [2], [3], [4]

## Sources
- Checked against: garura 025280d38acb23c0ac5fc551b6cdb2e9e61ebd1e
- [1] document: garura:core/components/commands/specify-product/reference/ice.md:5-18
- [2] document: garura:docs/adr/075-the-product-model-takes-the-idsd-v4-shape-with-ice-inside-each-feature-page.md:66-68
- [3] document: garura:core/components/commands/specify-product/reference/ice.md:26
- [4] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:58-70

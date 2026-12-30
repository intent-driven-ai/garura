# ADR 088 — One Yes to the Page With the Tree Also Confirms Its Features

**Status:** Accepted
**Date:** 2026-12-30
**Level:** framework
**Decided by:** the product owner, who ordered it and said yes to the page with its three answers · **Decided in:** #1283
**Amends:** none
**Affects:** `/specify-product`, its `features.py` and `set_stage.py`; `run_check.py` in `commands/_shared/`; the side panel of `/view-executor`; the work list of `/view-orchestrator`, which reads from the approvals what an issue serves. A model written from code keeps the pages of its features
**ICE impact:** `/specify-product` S5, S32 and S33 say something new.
**Business intent check:** instance — business intent 38, "Agree what the product must do".
**Related:** ADR 087, #1146, #1282

## Context

Since #1146 the features of a change came on pages of their own after the last page, because one yes had confirmed about 250 features that no page showed. Since ADR 087 the last page shows every changed line of every feature. The product owner was then asked about the same features again: "you showed me the whoel tree and now you are showing me features again? what is this?"

## Decision

1. One yes to the last page confirms every part of the change that the page names: its business intents, its capabilities and its features.
2. In the same reply the person can refuse a feature by name, with the reason. The yes holds for the rest. A feature this change added is dropped. One that was there before says again what it said, and the README keeps why.
3. What changes in other pages because of a refusal does not bring the page back. The person is told which lines. A new question does bring it back.
4. An answer that changes a line of the model is a correction: the page comes again, and nothing is confirmed before the yes to it.
5. An older assumption that a changed feature rests on stands with that feature, since the page that showed it is gone.

## Consequences

- A person answers one page for a change, whatever the number of its features.
- A part an earlier run left proposed is not confirmed by the yes, and the page names it.
- After a refusal, a sub-agent takes the refused change out of the other pages. Nobody approves those lines first; the reply names each.

## Alternatives Considered

- **Keep the second page, only for features with a question**: the questions stand on the last page already.
- **Show the page again after a refusal**: the person would read the whole change again for something they decided a moment ago.

# The product manager shows why a change is needed and the exact change in the tree of the product model, and guesses nothing

The product manager shows the person why a change is needed, where it stands in the product model, and the exact change. It guesses nothing.

**Priority:** #1271 (`/learn-work` leaves the product model alone) waits for this. When it has landed, that work runs `/specify-product` again, and that run tests it.

## What the product owner said on 2026-12-30, on the page to approve of #1271

- "you are showing me "What changed since last time". what you should show is "why is this needed"; and if you cant find that out, then call it so. do not try to assume anything here."
- "the product model has a structure. and pm sub-agent should show the id of intent, capability and its feature in a tree and then show the exact change.. the current structure is wrong"
- "as product-manager, you are working off of the brief, code or product-model. you are not supposed to take guesses. you can read the context tool and see if anythign exists"

## What happens today

- The page has a part "What changed since last time", also when that helps nobody to decide.
- It lists the changes under three headings: business intents, capabilities, features. Nobody sees which feature belongs to which capability, and which intent that serves. Only a few ids are shown.
- Many changed lines are only counted ("22 more lines of its page changed").
- The product manager writes down things it assumed. The page of #1271 had four, and only their number was shown.

## What should happen

1. **"Why is this needed"** stands in the place of "What changed since last time". The reason comes from the brief, the issue, the code, the product model or the context tool, and the page says from which. When none of them says why, the page says so: "Nothing says why this is needed." It is never made up.
2. **The changes stand in one tree,** as the product model is built: the business intent, under it the capability, under that the feature, each with its id and its title. The exact change stands where it belongs. A part that did not change is there only to show the place. For example:

   ```
   bi-47  Learn from each piece of work and use it in the next
     was:  ... update the project context as well as the product model ...
     now:  ... update the project context ...
     └─ cap-learn-work  Learn from merged work and record the sign-off
          └─ fn-find-lessons  Find the lessons in the merged work
               was:  A lesson is about the design, the UX or the ways of working.
               now:  ...
   ```

3. **No guesses.** The product manager works from the brief, the code and the product model, and may ask the context tool whether something is there. What none of them says is a question to the person, not an assumption.

## To settle in the design

- An assumption is part of the product model today (`ASSUMPTIONS.md`, a tag on a rule, the check, the skill `author-product-spec`). What becomes of it, for new changes and for the assumptions that are there?
- "Show the exact change": which lines stand on the page, and what becomes of the ones that are only counted now? A "Must never" that goes away is always shown today.
- When a page is shown a second time, does the person still see what they corrected, and where?
- A feature can serve more than one intent, and `DATA.md` stands in no branch of the tree.

## Where

The agent `product-manager`, the skill `author-product-spec` (with `reference/analysis.md`), `_shared/analysis.py`, `handoff.py`, `stop_page.py`, and `features.py` of `/specify-product` with its `ice.md` (S7, S12, S18, S33). ADR 086 says what the page holds, so it is amended.

Follows #1277 and #1280, on main df89daaa.

Serves: garura fn-write-model-from-brief


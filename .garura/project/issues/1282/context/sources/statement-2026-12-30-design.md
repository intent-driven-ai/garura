# What the product owner typed on 2026-12-30, about #1282

"yes to the design, and yes to push and PR"

The design they said yes to, with its answer to each of the four points that #1282 leaves to settle:

## What will be different

The page shows why a change is needed, then the change itself in the tree of the product model. Nothing on the page is a guess.
When no source gives a reason, the page says "Nothing says why this is needed."

- Why: the product manager names the source of the reason and quotes its words. A script checks that the source holds those words.
- Tree: a script builds it by comparing the model before and after the run. The product manager no longer picks lines, so it cannot leave one out.
- No guesses: the check refuses a new assumption. The product manager asks the person instead, and proposes an answer only when something backs it.

## The four points

1. Assumptions: no new ones, and the old ones stay. This also holds with --from-code. An old one stays until a change reaches it. Then a source backs it, the person is asked, or it goes. The product manager asks only what changes what gets built.
2. Exact change: every changed line is shown, and none is only counted. Long lines are cut to the words that changed.
3. Second showing: the person's corrections are marked in the tree. Their words stand once above the tree. Each line that changed since they last saw the page is marked "after your correction", and a change that was undone is marked "taken back".
4. Several intents, and DATA.md: a feature stands once, under its first intent, with "also serves" and the other intent beside it. Changes to DATA.md, a domain page or the rules for the whole product stand below the tree, with the same was and now. Today's page leaves out changes to the rules for the whole product.

## What stays as it is

The page where the person answers features by name, the layout of the --from-code pages, and the page of /fix-work.

When a person has approved a change of the product model on the page that shows its tree, `/specify-product` does not ask them about the same features a second time.

## What happens today

The last page of `/specify-product` shows what every business intent, capability and feature said and says now. The yes to it confirms only the intents and the capabilities. Then the features come again, on one page for each capability, and the person has to say yes to each page.

The product owner on 2026-12-30, in the run for #1282: "you showed me the whoel tree and now you are showing me features again? what is this?" And then: "file the issue also fix this in the specify-product".

The second round comes from #1146: one yes had confirmed about 250 features that no page showed. With the tree of #1282 the page shows each changed feature with its exact change, so nothing is confirmed that the person did not see.

## What should happen

1. The page names each feature of the change among the parts that its yes confirms.
2. One yes confirms all of them: the intents, the capabilities and the features.
3. The person can still refuse a feature by name with a reason, or answer a question about it, in the same reply.
4. A feature that the page does not show is not confirmed. It stays proposed, and the page names it.
5. With `--from-code` nothing changes: no tree is shown there, so the features are still put to the person by name.

## Where

`features.py`, `handoff.py`, `run_check.py` and `set_stage.py`, and `SKILL.md` with `ice.md` (S5, S18, S32, S33) of `/specify-product`.

Built on the same branch as #1282, in a commit of its own.

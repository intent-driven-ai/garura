# The doubt check on risky work

`build-work` opens this page for a task, and `fix-work` for a fix, that really touches sign-in, permissions, secrets,
payments, a deletion, a data migration, a deploy or anything `git revert` cannot undo, with `checks.doubt-check` on
`once` or `twice`. No other work opens it. No code is written before the person's yes. `<T>` is `<W>/task-<id>/` for a
task and `<W>/` for a fix; a call for a fix leaves `--task <id>` out.

1. **Write the approach.** `<T>/approach.md` holds two parts and nothing else. `## Approach`: what you mean to do, in
   three to five sentences. `## Contract`: what it must meet, a bullet each, word for word: the criteria and "Must
   never" lines, each with its id and those two words; what the design says about this part; each line of `revert_flags`. Write no reason
   for it and never that it is right: the reviewer must not know.
2. **Have it doubted.** `python3 <S>/doubt.py brief --command <command> --issue-dir <I> --task <id>` writes the brief.
   Refused: correct the file. Start the `fresh-eyes-reviewer` agent on `models.reviewer` with the `prompt` line it
   prints and no other word, at the `effort` it prints (the Agent tool's `effort`). Save its answer to `<T>/doubt.md`.
3. **Class each finding** by reading the approach and the contract again. The findings are not a verdict; you decide.
   - A real fault: change the approach.
   - A trade-off: keep the approach, and show the person what it costs.
   - Noise: drop it, with why.
4. **On `twice`, have it doubted once more**, also when nothing changed. Write the approach as it is now, with nothing
   of what was found or changed, and do step 2 again: it is a new agent, and it must not know that another one looked.
   Save its answer to `<T>/doubt-2.md`, and class each finding as in step 3. There is no third look.
5. **Ask once.** Write the page by `_shared/asking-a-person.md` to `<T>/stop-draft.md`. "What you approve" says the
   approach as it is now, and what cannot be undone. Then add a part `## What the doubt check found`: each finding in a
   line, with its class and what changed because of it, or that it found no fault. After two looks, say what "the first
   look" and what "the second look" found. Check it with `python3 <S>/stop_page.py --command <command> --issue-dir <I>
   --doubt --task <id> --draft <T>/stop-draft.md`, show `<T>/stop.md` exactly as it is, and wait. This is the one stop,
   in auto mode too.
6. **Record their yes**: `python3 <S>/run_check.py stop --command <command> --issue-dir <I> --doubt --task <id> --answer
   "<their words, as typed>"`. Only then write the first test. They want it another way: change the approach, and show
   a new page.

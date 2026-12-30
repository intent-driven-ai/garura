`/learn-work` should teach the project one thing: how we write code here. Today it does two other things as well. It offers lessons that teach nothing new, and it changes the product model.

**Decided by the product owner on 2026-12-30:** "we are dropping product model from learn work. learn work will only do project-context". Keeping the product model up to date with what was built becomes the work of Argus.

## Steps

1. Run `/learn-work garura #1198`.
2. Read the page it asks the person to approve.

## What happens

**1. Most of the lessons are not lessons.** It drafted seven, and the context called all seven "new". The person kept three. The other four:

| Lesson | Why it teaches nothing new |
|---|---|
| Show the person everything their yes will write | Most of it is held already: the project's context has "Tie a person's yes to the exact text they read" (from #1216), and the command standard has the rule of one page at every stop (rule 14). |
| Two commands share a sub-agent, a command never calls another | It is ADR 080 and rule 16 of the command standard. |
| What it means that a stop is turned off | It says what the product does, not how we write code. |
| A script reads the project's own way from a context page | One script does this, and the page it reads is in the project's context already. |

**2. It changes the product model.** The same page asked for a yes to nine, later ten, changes of the product model. They took up most of the page. Each time the lessons are drafted again, a product manager agent compares everything with the model again. It ran twice for #1198, and it was the largest agent of the run both times (about 138,000 and 146,000 tokens; the lessons analyst used about 67,000).

**3. The person cannot tell what they would learn.** The lines are written for the builder, and no line shows the code. The person understood a lesson only when it was shown as the code an agent would write by itself, beside the code we write here. (#1248 is about the wording.)

## What should happen

1. **`/learn-work` writes to the project's context only.** It does not read, compare or change the product model, starts no product manager, and shows nothing about the model on its page.
2. **A lesson is about how we write code here:** something the next agent that writes a script would get wrong if nobody told it. What the product does, and what a decision record or a standard of the project already says, is no lesson.
3. **Few lessons, or none.** Seven is the most a run may bring, not a number to reach. "Nothing to learn" is a good result.
4. **Each lesson shows the code:** what an agent would write by itself, what we write here, and why. The one that worked:

   ```python
   # An agent would write this. It asks for a new review although no code changed.
   if verdict_sha == head_sha:
       merge()

   # We write this. It knows which later commits leave an approval standing.
   base = review_record.base_ref(read, base_branch, remote)
   fresh, why = review_record.is_fresh(read, verdict_sha, head_sha, base)
   if fresh:
       merge()
   ```

## Where

- **What it promises:** `core/components/commands/learn-work/reference/ice.md`: the goal, S2 (what a lesson is), S19 (what the context judges) and S20 (the product model, which goes).
- **The steps:** `SKILL.md` (steps 3, 4, 6 and 7), `reference/run.yaml`, and `scripts/lessons.py` (`by_the_manager`, `start_manager`, `model`, and the model's part of the page).
- **The agents and the skill:** `lessons-analyst.md`, `product-manager.md` (its two jobs for `/learn-work`), `author-lessons` (it also lists what the product now does differently), `_shared/agent_limits.yaml`.
- **The judge:** `core/tools/context/judging.py`. It compares a lesson with the project's context and Phoenix context. To find out: why it missed the lesson from #1216, and how it can see the decision records and `docs/standards/`.
- **What else says that `/learn-work` updates the model:** the panel's Drift list, ADR 080, `docs/`, the glossary, and the product model itself ("Update the project context and the product model on a person's yes").

## To settle in the design

Until Argus does it, nobody compares landed work with the product model by itself. A person can still change the model with `/specify-product`.

The lesson "Check what a sub-agent changed. Do not take its word for it." (from #1198) tells a builder to copy the code in `lessons.py` that compares the files before and after the product manager worked. That code goes when the product model goes. So move it to `_shared/` first and point the lesson there, or the lesson names code that is gone.

## Related

- #1248: a person can understand each lesson. Its part about the lines of the product model falls away.
- #1246: one known lesson stops the whole run. Its remark that no product manager is started falls away.
- #1239 and #1256: the Drift list, which waits for the model to catch up.

Seen on main 4d939075.

Serves: garura fn-find-lessons fn-update-context-and-model

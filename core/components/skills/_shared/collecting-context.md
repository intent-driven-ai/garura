# Collecting what you must know

Before your work, when your brief says so, ask the context tool with your brief's commands. It gives sections in their own
words, never a page or a place, and you look for none.

1. **Say the work and the project** in two sentences, and use the same words in every request. The work: what is to be done.
   The project: what it is and for whom; its industry, country and size when the files say them; whether people sign in, it
   has screens, or other systems call it; each technology, cloud and structure that is decided, or that nothing is. Add no
   fact the files do not say.
2. **See what you hold** with `have`; when it is enough, go to your work. Else see what there is with `offers`.
3. **Ask once, for all you need:** `ask --work "..." --project "..." --want <kinds, with commas> --question "..."`, at most eight
   questions. For each area your role decides and the project leaves open, ask what has to be decided there and what there is
   to choose from. Add `--topic "..."` for each subject the work touches, named or not, in one to three words an engineer would
   look for ("refund", "screen reader"). Leave `--search` out unless `offers` gives you a reason. A rule with `decides` says
   which questions to settle and how to weigh them: work by it.
4. **Judge it yourself.** When something is missing, ask once more, for that only; never for what you hold.
5. **What nothing answered**, and the work cannot be done without:
   - What the product must do is a question for the product owner. Never research it.
   - What follows from a choice still open (the framework of a language nobody chose) is collected after the choice.
   - The rest you research, when your brief says you may: open the page of whoever makes the thing or the rule, and say only
     what it says; when no page answers, say what you know. Hand each over with `answer --question "..." --answer "..."
     --source web --link <address>` (or `--source model`), its first sentence saying what to do. It waits for a person, and
     nobody uses it before, you neither. When you may not research, say in your answer what you could not learn.
6. **What a person must settle stops you:** a choice, a conflict, a section marked `new_decision`, an answer from outside, or a
   question for the product owner the work hangs on. Form your own recommendation first, write nothing of the work, and hand
   in `needs-person` as `handing-in.md` says. You are started again with the answers.
7. **Teach the context** at most two rules a job, and only what another project can use: a question nothing answered that you
   settled, a person's correction, or a rule that was wrong or missing for this kind of project. No name, no answer that fits
   this product alone, nothing only your role may know. `rule draft --title "..." --when <fact>=<value> --do "<what to do or
   ask>" --because "..."`, with `--id <the answer or correction a person approved>` or `--source finding|web|model --rests-on
   "..."` (and `--link` for the web), and `--decides "<area>"` when it says what must be decided. Having none is a right
   answer; a draft waits until people let it in.

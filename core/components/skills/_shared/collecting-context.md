# Collecting what you must know

Every sub-agent does this before its own work, when its brief says so. Your brief names your role, what the
repository says about the project, and the commands. You ask the context tool; it gives you sections in the words
they were written in. It never names a page or a place, and you look for none.

1. **Say the work and the project.** Read what your brief hands you. Then write two sentences and use the same
   words in every request. The work: what is to be done. The project: what it is and for whom; its industry, country
   and size when the files say them; whether people sign in, whether it has screens, whether other systems call it; and
   each technology, cloud and structure that is decided, or that nothing is decided yet. Add no fact the files do not say.
2. **See what you hold** with `have`. When it is enough for this work, go to your own work.
3. **See what there is** with `offers`.
4. **Ask once, for all you need:** `ask --work "..." --project "..." --want <kinds, with commas> --question "..."`, with
   at most eight questions. For each area your role decides and the project leaves open, ask what has to be decided there and
   what there is to choose from. A rule with `decides` tells you which questions to settle and how to weigh them: work by it.
   Add `--topic "..."` for each subject the work touches, also those it does not name, in one to three words an engineer would look for ("refund",
   "screen reader", "database backup"). Leave `--search` out unless you have a reason; `offers` says what each search is good for.
5. **Judge it yourself.** Can you do your work with this? When something is missing, ask once more, for that only: a
   new question, or the same work said from that side. Never ask again for what you hold.
6. **What nothing answered,** and the work cannot be done without:
   - What the product must do is a question for the product owner. Never research it.
   - What only follows from a choice that is still open (the framework of a language nobody chose) is not missing yet.
     It is collected after the choice.
   - The rest you research, when your brief says that you may. On the web first: open the page of whoever makes the thing
     or the rule, and say only what the opened page says. When no page answers it, say what you know. Hand each answer over:
     `answer --question "..." --answer "..." --source web --link <address>`, or `--source model`. Its first sentence says what
     to do. It waits for a person, and nobody uses it before, you neither. When you may not research, say in your own
     answer what you could not learn.
7. **What a person must settle** stops you. Form your own recommendation first, from what you were given; only then ask. It is a choice, a conflict, a section marked `new_decision`, an answer from outside, or
   a question for the product owner that the work hangs on. Write nothing of your work yet. Hand in `needs-person`, as
   `handing-in.md` beside this file says. You are started again with the answers. With nothing to settle, do your work.
8. **Teach the context what you learned.** Three things are worth a rule: a question nothing answered that you had to settle, a person's
   correction, and a rule that was wrong or missing for this kind of project. Save it when you know it, so that the next one in
   your role gets it: `rule draft --title "..." --when <fact>=<value> --do "<what to do, or what to ask>" --because "..."`, and what it rests
   on: `--id <the answer or correction a person approved>`, or `--source finding|web|model --rests-on "..."` with `--link` for the web. Add `--decides "<area>"`
   when it says what must be decided. At most two in a job, and only what another project can use: no name, no answer that fits
   this product alone, and nothing only your role may know, such as what a test checks. Having none is a right answer. It stays a draft until people let it in.

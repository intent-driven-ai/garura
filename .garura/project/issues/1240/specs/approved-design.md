# What the product owner approved for this issue, 2026-12-26, beside what the analysis holds already

The scope and both parts have to hold these too. Each is a promise a test can check, unless it says otherwise.

0. The order of reading, in the words shown to the product owner: "Shared parts that many files use come first, new ones at the top." So use by other files decides before the number of issues that changed a file, and a new file that others use comes before an old one. On #1206 about 50 files find room.

1. Room for tests: in a large change a quarter of the 200,000 characters is kept for tests, new test files first. What tests do not use goes to the other files.
2. Files of the product model are named in the facts, and their change is not handed over: the product manager compares those with the work, the analyst does not.
3. Every changed file is named in the facts with how much of it was read: whole, in part, or only named; for each file, how many other files of the project use it. The page gives the three counts.
4. The analyst opens whole the few files that most others use (an instruction in the skill, no test).
5. A lesson for the project's context says in a field of its own what the next builder would get wrong without it, in one line. The check refuses a lesson that lacks it. The page shows, for each lesson, its kind, what to do, and that line.
6. The check refuses a lesson for the project's context whose Recommendation names no file or function that is really in the project (a name in backquotes, found in the code or among its files). Domain knowledge is exempt: it may name words alone.
7. The page has one line that names each kind the work gave nothing, with its reason.
8. What is not learned takes less room on the page: what the model or the context says already is a count with a link, and only other reasons get a line each.
9. "yes, write all of it" is a plain yes at the stop of /learn-work, as is a yes followed by words that only repeat it (write, all, of it, them). "yes, but ..." and "yes, all except L3" stay no plain yes.
10. The context tool offers domain knowledge among the usual kinds of a builder, a tester and a reviewer (core/tools/context/asking.py), so that they see such a lesson at their first look.

11. One run brings at most 7 lessons (the product owner, 2026-12-27: "upto 7 lessons"), those for a decision record counted too, the most costly mistakes first. What the analyst found beyond them stands in lessons.json in `more`, each with `title` and `without_it`; the page says how many were left out in one line with a link to the list, and none of them is written. The check refuses an eighth lesson, and an item of `more` that lacks one of the two.
12. A lesson for the project's context is short enough to show: its rule before "because" is at most 25 words, and `without_it` at most 15. The check refuses a longer one and says how many words it has. So the page holds 7 lessons in 600 words.
13. In a large change, room that is left when every file has had its share goes to the files again in the same order, so that the most used are read further.

Decisions you may state as settled: one new shelf, `domain-knowledge`, and the other four places as they are; lessons on the shelf `work-intelligence` stay engineering practices and still wait for a second issue (the product owner said yes: Q2).

Your part on moving the lessons: the product owner's yes was to six lessons by name: stop and show the line; test each promise in a made-up folder; refuse first in a command not yet converted; run the touched tests while building; home, code, copy and executor; tie "done" to its commit. That list was made for eight kinds. With five kinds and these shelves only two of those six stand wrong (stop and show the line, which is a technical standard, and home, code, copy and executor, which is domain knowledge), and three others do (folders from where.py, a command's own file, the issue's name: technical standards). Say so in Q3 in plain words, and propose those five; "tie done to its commit" stays an engineering practice.

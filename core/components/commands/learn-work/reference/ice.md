# learn-work: intent, context, expectation

## Intent

Goal: after work merges, the project's context learns from it the patterns, the standards and whatever else it can store, each
lesson with the code to follow. A choice that is hard to undo becomes a proposed decision record. And record the person's acceptance of the work. Steps 7 and 10 of doneness.

Limits:
- The command holds the workflow: the steps, the stop and the checks. Sub-agents do the work, and it never calls another command.
- The lessons analyst collects, by script, and drafts. It does not decide what is worth learning.
- The context decides that for each lesson, and says why. What the product does is no lesson, and the product model is neither read nor changed.
- A lesson rests on the code and the tests that changed, the decision records, the design, the issue's short-term context and what reviewers wrote on the
  pull request. The message of a commit and a doc are no source. Few lessons, or none, is a good result.
- A person's yes on one page comes before anything is written; `human.learn-work` turns that stop on or off, and turned off is a standing yes.
- The hidden eval, what its author asked or was told, and what an earlier run of this command left are never collected.
- Each lesson is a rule, "When X, do Y, because Z", on one shelf of the project's context: standards, design, domain knowledge, work intelligence or templates.
  It tells the next builder here what they would get wrong untold, and shows the code of this project to follow. General practice stays in Phoenix context: nothing is written there, and `--promote-to-phx` only submits.
- A decision record is drafted after the yes, by a new lessons analyst, and stays proposed. The UAT sign-off is the person's own words.

Fails if:
- a lesson has no evidence, or rests on a commit's message or a doc, or shows no code to follow, or is not a rule a future run could follow, or only retells how one thing was fixed, or anything of the hidden eval was collected;
- the context or a decision record was written with neither a plain yes nor the stop turned off, or a line of the changelog or of the product model was written at all;
- anything was written to Phoenix context, or a lesson submitted to it names the project, a client or a person;
- a run that found nothing worth learning, or whose person wanted none of it, could not close, or did not say why;
- a decision record was marked accepted;
- a UAT sign-off was recorded on "sounds good" or any reply that is not an explicit yes, or without what was checked and the QA verdict.

## Context

- Who runs it: the product owner, a tech lead or the developer, after `merge-work` (and `validate-work`), for one issue, a range of commits or merged pull requests.
- What it reads: nothing of the work itself. The lessons analyst's script reads the merged commits and the files they changed, `<specs>`, the issue's notes, the pull
  request's comments and reviews when they can be read, the run records and `<arch>/CONSTRAINTS.md`.
- What it writes: lessons in the project's context, proposed decision records, one UAT comment on the issue, its status and run record.
- Who checks it: its scripts (`lessons.py check`) and the person.

## Expectation

- Scenario: S1 — for one issue, a range of commits (both ends included) or of merged pull requests, the lessons analyst collects by script each merged commit once, found with git alone, by its title and never its message, each code, test, design and decision record file it changed, never a README, a page of a docs folder that is no decision record, or a page of the product model, with its change (at most 200,000 characters: a new file that other files of the project use first, then the files by how many others use them, then by how many issues changed them, a used one with its opening text, and a quarter kept for tests, new ones first; in a large change the room left after every file had its share goes to the files again in that order), each such file with how much of it was read (whole, in part, only named) and how many other files use it, the tasks, what the person gave with the issue, the issue's questions, answers and corrections, the notes of work done by hand, with --unfiled also what was kept before the work had an issue number (else one line says it waits), the approvals, the fix-work runs, the noticed lists and the To set up items, and, when pull requests can be read, the verdicts and every other word of people who may write to the repository, in a comment, in a review and at a line of the change, without saying whose they are; it says once what was not kept or could not be read; nothing is read through a link, a file named like a secret is left out, a value that looks like one is blanked, and what an earlier run of this command wrote or committed is no fact
- Scenario: S2 — each lesson is a rule "when X, do Y, because Z" that cites evidence the script collected, never commits alone, and a lesson on standards, design or templates cites a file that was built; each, one for a decision record too, shows the piece of code of this project to follow, with its file, and the check finds those lines word for word in the project, also on the branch the work landed on in a clone; each says what the next builder would get wrong without it and, domain knowledge apart, its Recommendation names a file or function that is in the project; a run brings at most 7 lessons, those for a decision record too, the most costly mistakes first, and names what it found beyond them, each with a title and what goes wrong without it; the draft accounts for each of the five kinds (engineering practices, technical standards, domain knowledge, templates, project decisions); a lesson that holds a person's name, an address, a path of this machine or a secret is refused
- Scenario: S3 — on the person's plain yes each lesson the context took is written to the project's context by the context itself, where a later issue's lookup finds it; an outdated section is replaced and the rest of its page stays as it is; what is written is exactly the text the page linked, and when the lessons, the verdicts or the page changed after the yes nothing is written
- Scenario: S4 — nothing is written to Phoenix context or Garura's own; a write there, and a write no person approved, is refused
- Scenario: S5 — a line for the release notes is no lesson: the check refuses it, and the run writes nothing to the changelog
- Scenario: S6 — a decision record is drafted after the yes by a new lessons analyst, from its lesson's brief, and stays proposed
- Scenario: S7 — UAT is recorded only on an explicit yes, as one issue comment with who, when, what was checked, the newest QA verdict and what that verdict did not check, such as the hidden tests when they are off; where the tracker shows a write first, nothing is written there before the person saw it and said yes
- Scenario: S8 — the person is asked once; with human.learn-work on nothing is written before a plain yes, which may be followed only by words that repeat it ("yes, write all of it"), and with it off what was taken is written and the skipped stop is recorded
- Scenario: S9 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one short record and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in runs/approvals.md at each
- Scenario: S11 — a run that finds no merged commit, no merged pull request, no run record and no short-term context says so plainly
- Scenario: S12 — at summary and full, a run that skipped a step, or whose stop the person neither answered nor switched off, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S13 — with human.learn-work on, the person approves one page, whole, that stop_page.py checked, shown exactly as it is, with what is learned and where it goes, of each lesson its kind, what to do, what goes wrong without it and the code to follow in a block, what is not learned and why, what is said already as one count with a link, how many lessons beyond the 7 were left out with a link to them, none of which is written, one line on the kinds the work gave nothing, how many changed files were read whole, in part and only named, with a link to the list, every open question and links to the evidence; everything the yes writes is named and linked in full, old beside new where a section is replaced, however much it is; a run whose lessons were drafted and judged and that ended before the person answered goes on to that page when it is picked up, at every value of `evidence`, `off` too, without an agent making them again
- Scenario: S14 — every review finding a person accepted instead of fixing, and a quality guard that was off, is collected, shown on the page and written in the sign-off as still owed
- Scenario: S15 — the lessons analyst asks the context for what its role must know, no part of the command names a page of the context, and at summary and full the run proves who asked and what came back from which tier
- Scenario: S16 — a script says on which model and at which effort each agent starts; the lessons' check names every problem at once, all of them go to one new lessons analyst, once in a run, and when the check still fails the run stops and shows the person what fails
- Scenario: S17 — with --promote-to-phx, lessons already in the project's context are shown as the rules they would be, the person is asked once which go, and on a plain yes each is submitted to Phoenix context's reviewer as a draft, by script
- Scenario: S18 — a lesson that names the project, a client or a person is refused by script and never submitted; nothing is written into Phoenix context itself
- Scenario: S19 — the context says of each lesson that it is new, out of date, already said, seen on one issue only or not a lesson, with the reason, from its rule and the text that would be written; it compares each with the project's context, its accepted decision records, its written standards and Phoenix context, and never with the product model; one that a record or a standard says is already said; one that says what the product does is not a lesson; one that would leave the next builder here doing the same as before is not a lesson, and one that says which part of this project to use, and how, is; it is asked again whenever a lesson or the person's word on it changed; an accepted decision record or a written standard is never called out of date: a lesson against one is new and says so; a work intelligence lesson names two issues or more, and what one issue showed waits with it; when it cannot judge, nothing is learned
- Scenario: S21 — when nobody took anything, the run says there is nothing to learn and why, asks nothing, writes nothing and closes as done; it closes as done too, with nothing written, when the person turns everything down
- Scenario: S22 — with the code in repositories of its own, the run learns from what landed in each, as the issue's record holds it, names the ones where nothing landed yet, and rests the sign-off on the worst verdict of them; everything it writes stays in Garura's home

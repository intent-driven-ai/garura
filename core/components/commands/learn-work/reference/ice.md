# learn-work: intent, context, expectation

## Intent

Goal: after work merges, write down what it taught, where the next person or agent will find it,
and record the person's acceptance of the work. These are steps 7 and 10 of doneness: knowledge
updated and UAT signed off.

Limits:
- What happened is collected by a script, from the merged commits, the tasks, the review and QA
  verdicts, the run records and `<arch>/CONSTRAINTS.md`; a lesson cites the evidence it rests on.
- Each lesson is a rule: "When X, do Y, because Z". It goes to one place: the project's context,
  an ADR, or the changelog.
- A context lesson is only proposed, as a context update; a person approves it. The command
  never writes a context file, never writes to Garura's own context or the global context, and
  never promotes anything: promotion is a person's act.
- An ADR is drafted through the author-decision skill and stays proposed.
- The changelog is appended to in Keep a Changelog style; no existing line is changed or removed.
- UAT is recorded on the issue only on the person's explicit yes, with who, when, what was
  checked and the QA verdict it rests on.
- It asks the person once, and the stop is the setting `human.learn-work`.

Fails if:
- a lesson has no evidence, or is not a rule a future run could follow;
- a file under the project's context, Garura's context or the global context was written by the
  run, or a context update was approved or applied by it;
- an existing changelog line changed or disappeared;
- an ADR was marked accepted;
- a UAT sign-off was recorded on "sounds good", "whatever you think" or any reply that is not an
  explicit yes, or without what was checked and the QA verdict;
- something was proposed or written while the stop was on and the person had not said yes.

## Context

- Who runs it: the product owner, a tech lead or the developer, after `merge-work` (and
  `validate-work`), for one issue or a range of merged pull requests.
- What it reads: the merged commits and the issue's `<specs>` in the merge; the pull request's comments through
  the shared tracker client; the issue's run records and status files; `<arch>/CONSTRAINTS.md`; the docs;
  `CHANGELOG.md`; the entries of the context gathered for the run.
- What it writes: waiting context updates in the issue's short-term context, proposed ADRs,
  `CHANGELOG.md` entries, one UAT comment on the issue, its status and run record.
- Who checks it: its scripts (`lessons.py check`, `changelog.py verify`) and the person.

## Expectation

- Scenario: S1 — the merged commits and tasks, the review and validate verdicts of people who may write to the repository, the approvals, the fix-work runs, the noticed lists and the To set up items are collected by script, for one issue or a range of merged pull requests; with no run records it says plainly what is not kept to learn from
- Scenario: S2 — each lesson is a rule "when X, do Y, because Z" that cites evidence the script collected
- Scenario: S3 — lessons go to the project's context only as proposals a person approves, each one a waiting context update
- Scenario: S4 — nothing is written to Garura's or the global context; promotion is a person's act
- Scenario: S5 — a changelog entry is appended, never rewritten
- Scenario: S6 — an ADR is drafted through the author-decision skill and stays proposed
- Scenario: S7 — UAT is recorded only on an explicit yes, as one issue comment with who, when, what was checked, the newest QA verdict and what that verdict did not check, such as the hidden tests when they are off
- Scenario: S8 — the person is asked once; with human.learn-work on nothing is proposed or written before a plain yes, and with it off the skipped stop is recorded
- Scenario: S9 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in runs/approvals.md at each
- Scenario: S10 — a doc that names a changed file and was not changed after it is listed as stale, or "can't tell" when the order cannot be read
- Scenario: S11 — a run with nothing merged and no run record says so plainly
- Scenario: S12 — at summary and full, a run that skipped a step, or whose stop the person neither answered nor switched off, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S13 — with human.learn-work on, the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is, with every open question and links to the evidence
- Scenario: S14 — every review finding a person accepted instead of fixing, and a quality guard that was off, is collected, shown on the page and written in the sign-off as still owed
- Scenario: S15 — the practice pages the run must have are copied into its own folder when it starts, the context-gatherer adds the ones this work needs, every skill and agent reads only those copies, and a must page that no tier of the context holds stops the run and is named

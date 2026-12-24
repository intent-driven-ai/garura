# learn-work: intent, context, expectation

## Intent

Goal: after work merges, write down what it taught, where the next person or agent will find it, and
record the person's acceptance of the work. Steps 7 and 10 of doneness: knowledge updated, UAT signed off.

Limits:
- The command holds the workflow: the steps, the stops and the checks. The lessons analyst drafts the lessons and,
  after the yes, the decision records; scripts collect, propose, append and post.
- What happened is collected by a script, from git and the issue's short-term context, with no pull request needed; a lesson cites the evidence it rests on.
- The hidden eval, and what its author asked or was told, is never collected. Out-of-date documents together make at most one lesson.
- Each lesson is a rule: "When X, do Y, because Z". It goes to one place: the project's context, an ADR, or the changelog.
- A context lesson goes to the project's context, where every later issue finds it, only on the person's plain yes at
  the stop; that yes is the promotion. A script writes it, never a hand or an agent, and a lesson that
  supersedes a page changes that page. Nothing is written to Phoenix context: `--promote-to-phx` only submits.
- An ADR is drafted after the person's yes, by a new lessons analyst, and stays proposed.
- The changelog is appended to in Keep a Changelog style; no existing line is changed or removed.
- It asks the person once, and the stop is the setting `human.learn-work`. The UAT sign-off is the person's own words.

Fails if:
- a lesson has no evidence, or is not a rule a future run could follow, or anything of the hidden eval was collected;
- a file under the project's context was written without the person's plain yes, or anything was written to Phoenix
  context, or a lesson submitted to it names the project, a client or a person;
- an existing changelog line changed or disappeared;
- an ADR was marked accepted;
- a UAT sign-off was recorded on "sounds good", "whatever you think" or any reply that is not an
  explicit yes, or without what was checked and the QA verdict;
- something was proposed or written while the stop was on and the person had not said yes.

## Context

- Who runs it: the product owner, a tech lead or the developer, after `merge-work` (and `validate-work`), for one issue, a range of commits or merged pull requests.
- What it reads: nothing of the work itself. Its script reads the merged commits with their whole messages, `<specs>`, the issue's questions,
  answers and corrections, the pull request's comments when they can be read, the run records, `<arch>/CONSTRAINTS.md`, the docs and `CHANGELOG.md`; the lessons analyst reads what the
  script collected and what the context holds for its role.
- What it writes: the approved lessons in the project's context, proposed ADRs,
  `CHANGELOG.md` entries, one UAT comment on the issue, its status and run record.
- Who checks it: its scripts (`lessons.py check`, `changelog.py verify`) and the person.

## Expectation

- Scenario: S1 — for one issue, a range of commits (both ends included) or of merged pull requests, a script collects each merged commit once, found with git alone and with its whole message, the tasks, the issue's questions, answers and corrections, the notes of work done by hand, with --unfiled also what was kept before the work had an issue number (else one line says it waits), the approvals, the fix-work runs, the noticed lists and the To set up items, and, when pull requests can be read, the verdicts of people who may write to the repository; it says once what was not kept or could not be read
- Scenario: S2 — each lesson is a rule "when X, do Y, because Z" that cites evidence the script collected
- Scenario: S3 — on the person's plain yes each context lesson is written to the project's context by script, where a later issue's lookup finds it, and one that supersedes a page changes that page; with no yes it only waits as a context update
- Scenario: S4 — nothing is written to Phoenix context or Garura's own; a write there, and a write no person approved, is refused
- Scenario: S5 — a changelog entry is appended, never rewritten
- Scenario: S6 — an ADR is drafted after the yes by a new lessons analyst, from its lesson's brief, and stays proposed
- Scenario: S7 — UAT is recorded only on an explicit yes, as one issue comment with who, when, what was checked, the newest QA verdict and what that verdict did not check, such as the hidden tests when they are off
- Scenario: S8 — the person is asked once; with human.learn-work on nothing is proposed or written before a plain yes, and with it off the skipped stop is recorded
- Scenario: S9 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in runs/approvals.md at each
- Scenario: S10 — a doc that names changed files and was not changed after them is listed once, with those files, as stale, or "can't tell" when the order cannot be read; a decision record is never listed, since it says what was decided on its day
- Scenario: S11 — a run that finds no merged commit, no merged pull request, no run record and no short-term context says so plainly
- Scenario: S12 — at summary and full, a run that skipped a step, or whose stop the person neither answered nor switched off, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S13 — with human.learn-work on, the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is, with every open question and links to the evidence
- Scenario: S14 — every review finding a person accepted instead of fixing, and a quality guard that was off, is collected, shown on the page and written in the sign-off as still owed
- Scenario: S15 — the lessons analyst asks the context for what its role must know, no part of the command names a page of the context, and at summary and full the run proves who asked and what came back from which tier
- Scenario: S16 — a script says on which model and at which effort each agent starts; the lessons' check names every problem at once, all of them go to one new lessons analyst, once in a run, and when the check still fails the run stops and shows the person what fails
- Scenario: S17 — with --promote-to-phx, lessons already in the project's context are shown as the rules they would be, the person is asked once which go, and on a plain yes each is submitted to Phoenix context's reviewer as a draft, by script
- Scenario: S18 — a lesson that names the project, a client or a person is refused by script and never submitted; nothing is written into Phoenix context itself

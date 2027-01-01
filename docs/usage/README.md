# Using Garura

This guide walks one piece of work through the 11 commands, from a product owner's brief to merged,
checked and accepted code. What each command reads and writes in detail is in
[commands](../components/commands.md).

The example is the clinic brief used in Garura's own tests
([`docs/evals/bakeoff/briefs/clinic/`](../evals/bakeoff/briefs/clinic/)): a small physiotherapy
clinic wants patients to book, move and cancel their own appointments online, with reminders, so
that fewer patients miss their visit. The outputs shown below are shortened and illustrative; a real
run's words will differ.

## Before you start

Install Garura into the project (see the [README](../../README.md#install), which lists what you need first) and open
`.garura/core/config.yaml`. The defaults are a good start: the person confirms the product model,
the UX, the technical design, the task list, the merge and the lessons, and every other step runs
without stopping. Turn a stop `on` or `off` under `human:`.

**Where issues live.** `tracker.platform` says where issues and pull requests are kept: `local`, `github` or
`gitlab`. When nothing is set it is `local`. The install fills it in from
the project's git remote, and nothing guesses it after that. The host's details (owner, name, host)
sit in its own block, `github:` or `gitlab:`. The code itself (branches and pushes) goes to the git
remote.

- `local` needs no GitHub, no GitLab and no extra setup, and every command takes the same steps.
  Issues, comments and pull requests are files on your machine, in each issue's folder under
  `.garura/project/issues/<n>/`: `specs/issue.md`, `review/comments.md` and `review/pr.json`. Git
  ignores them, so a comment never changes the branch it is about; back them up if you need them
  elsewhere. `/merge-work` merges with git into your base branch, and each command says in one line
  which remote step it skipped.
- `github` and `gitlab` keep issues and pull requests on that host.

**Issues in Jira, pull requests on GitHub or GitLab.** Add `issues: jira` under `tracker:` and fill the `jira:` block with
the site and the project's key. Each person installs Atlassian's command-line tool, `acli`, and signs in once with
`acli jira auth login --web`. Garura never sees a token. It works with Jira Cloud.

- An issue is its key: `/fix-work PAY-123`, the branch `fix/PAY-123-reset-link`, the folder
  `.garura/project/issues/PAY-123/`.
- Nothing is written to Jira until you have seen it. The command shows the text, the site and the line that sends it, waits
  for your yes, and runs that line in plain sight. The line first checks that you are signed in to the project's own site.
- **Let your own tool ask you too.** A rule that looks for Jira's address, or for `POST`, does not match these lines. In
  Claude Code, add these three to `permissions.ask` in your own settings, and it asks before each, also in auto mode:
  `Bash(*acli jira workitem create*)`, `Bash(*acli jira workitem comment create*)`, `Bash(*acli jira workitem transition*)`.
- `tracker-writes: off` under `human:` takes the question away, never the line in plain sight. It stands in a file the team
  commits, so whoever can commit to the project can turn the question off for everyone. Your own three rules stay yours.
- When Jira's answer to a write was lost, the command says that it may already be there and where to look. It never sends it
  a second time by itself.
- A finished issue moves to the state named in `jira.done`, or `Done`. When your workflow has no such move from where the
  issue stands, it stays open and the command says so.
- Garura never rewrites an issue's description. A verdict in a Jira comment counts only in the repository on your machine that sent it, because
  Jira tells nobody but an administrator who may write in a project.

`ado` and `linear` are accepted for `issues` and not built yet: a command that needs an issue stops and says so.

**Code in repositories of its own.** Garura can stand in a folder of its own, its home, and work on code in other
repositories: name each under `code:` in the config. Every command works that way. `/specify-product`, `/design-ux` and
`/design-tech` only read the code, in the folder where the team keeps it, as it stands there. From `/build-work` and `/fix-work` on, a session has one issue in one repository, and the copy it worked in
goes once the work has landed. An issue that needs several repositories has one plan, where each task names its repository, and one session for
each: `/build-work PAY-123 --code api` builds the tasks of the api, and a task that rests on another repository's waits for it. The issue closes when all of
them have landed. In the design, a repository may have a line of its own: ``Test command (api): `pytest` ``. Run the install
again after you fill the block: it lets several background sessions write in the home, on your machine only, and says so. Open the home once
yourself in Claude Code and accept its trust question, or no session can start there.

An older config with `platform:` or `trackers:` keeps working, and the next install turns them into
`tracker.platform` and says so.

**How deep to work.** `depth: standard` in the config is right for most work; see
[How deep to work](#how-deep-to-work) for `light` and `deep`, and for the settings you can change one by one.

**What you read.** At each stop a command shows you one page: what you approve,
what changed since last time, the assumptions that matter most, the questions that are open, each with
a proposed answer, and links to the full files. Your reply is recorded in your own words.

Before a change is built, you read its analysis. For a fix (`/fix-work`) it is short: what is wrong and why, which commit and issue it came
from, what will change, the tests, and what the agent assumed by itself. For a new requirement (the last page of `/specify-product`) it says
what is asked, why it is needed and where that reason stands, and then shows every line that changes, in the tree of the product model: the
business intent, under it the capability, under that the feature. What a line said before, and what is gone, is red. When no source gives a
reason, the page says so.
One yes confirms all of it, the features too. You can refuse a feature in the same reply, with your reason: "yes, but no to fn-x: nobody asked for it".
Say what is wrong in your own words, and the page comes back with a mark on what changed.

At any point, `/view-work` tells you where the work stands and which command comes next. To keep that in sight while you work,
open a [side panel](#beside-the-work-view-executor-and-view-orchestrator).

## 1. Say what you want: `/specify-product`

The product owner pastes the brief:

```
/specify-product We run a small physiotherapy clinic ... (the whole brief)
```

The brief names the users, the need and a measure ("no-shows fall below one in twelve within three
months"), so the command writes the model straight away. It keeps the brief byte for byte with the
issue, in its `context/sources/`, and writes:

- business intents, for example "Patients book and manage their own visits" with its proof (fewer
  than one no-show in twelve within three months);
- capabilities with an Actions table, for example *Cancel a visit*: who (the patient), what they
  give, what they get back, and when it is refused with the exact message;
- one feature page per thing a person does, each with its Intent, Context and Expectation, and
  "Must never" lines such as "a patient cancels someone else's visit";
- `DATA.md`: the things the product keeps (patients, physiotherapists, working hours, visits) and
  their states.

Every number cites its line of the brief, such as `(brief.md:14-15)` for the 24-hour free
cancellation; what the brief does not say is a question to you, never a guess. Nothing names a
technology. The command then shows one page with every open question at once, each with a
proposed answer. A fresh-eyes reviewer compares the model with the brief first, once at `standard` and twice at
`deep`; at `light` you are the one who checks it:

```
Q2  How does a patient prove who they are without a password?
    Proposed: a one-time code sent to the phone number they booked with.
    Rests on: brief.md:22 ("must not make patients create a password").
```

The product owner answers and says "yes". Only then do the pages move to `confirmed`.

**A change of mind.** Later the clinic sends `change.md`: a waitlist, and no late-cancellation
fee after all; three late cancellations block online booking instead. Run `/specify-product` again
with it. The command applies the decision everywhere: the fee feature shrinks to a short stub that
names what replaced it, and every page that still mentioned the fee is rewritten.

**A bug.** When what you typed turns out to be a bug, the product model already says what is right, so nothing in it changes. The command
keeps the lines the bug breaks with the issue and tells you to type `/fix-work`, which starts its search for the cause from them.

## 2. Design the screens: `/design-ux`

```
/design-ux
```

It designs one flow per journey (book a visit, move it, cancel it, the front desk's day view), and you see the
screens before you say yes. How you see them follows the depth, or `screen-flows`:

| `screen-flows` | What you look at |
|---|---|
| `wires` (light) | `.garura/product/ux/SCREENS.md`: a table of every screen, and each one drawn in text |
| `wireframes` (standard) | grey pages in your browser, with the real labels and messages |
| `designed` (deep) | the same pages with the colours, type and spacing of `.garura/product/ux/DESIGN-SYSTEM.md`, right on a phone and at a desk |
| `off` | the table alone, with nothing drawn and no stop |

**Open the pages** with a double-click on `.garura/product/ux/index.html`, or type `open .garura/product/ux/index.html`. They need no
server and no network. The index lists every flow and screen by person, with the features each one serves. In a flow you
go from screen to screen by its own buttons and links; the line above the screen shows it filled, empty, loading, with
each refusal and done, and a switch shows it at the width of a phone.

Each page is drawn by a script from a short text beside it, `.garura/product/ux/screens/<flow>.md`. Builders, test writers and
reviewers read that text. To change a screen, say what should change, or change the text and run the command again; never
change the HTML. Every refusal of the feature pages is named there by its row of the Actions table, `Cancel a visit >
less than a day is left`, and the script fills in the words from that one row. Each flow states its accessibility floor
(keyboard path, focus order, labels, contrast, motion), and on `designed` a script computes the contrast of the colours.

A project whose flows are pages of words, `.garura/product/ux/flows/<flow>.md`, keeps them. A flow gets its drawn page when a
change touches it.

The command never changes `.garura/product/product/`; where the model is silent it writes a question instead.

## 3. Decide how to build it: `/design-tech`

```
/design-tech
```

It reads what the repository already uses and follows it. It writes `.garura/product/arch/DESIGN.md` (the stack
with a documentation link for each choice, storage for every thing in `DATA.md`, one interface for
each action, one error code for each refusal, and how a repeated booking request is recognised),
the quality bar in `.garura/product/arch/CONSTRAINTS.md` (for example, the test command, coverage and the page-speed
budget, each with the tool that checks it), and a proposed ADR for each choice that is hard to undo,
such as how a patient signs in. The person approves, and the ADRs they accept are marked accepted.

## 4. Plan the work: `/shape-work`

```
/shape-work patient self-booking
```

It finds the issue for the work or opens one, say `#42`, cuts `feature/42-patient-self-booking`,
and writes `.garura/project/issues/<n>/specs/plan.md` and `.garura/project/issues/<n>/specs/todo.md`:

```
- [ ] Task 1: Set up the test runner and the linter from CONSTRAINTS.md
- [ ] Task 2: A patient books a first visit of 45 minutes
- [ ] Task 3: A patient cancels a visit up to 24 hours before
- [ ] Checkpoint: booking and cancelling work end to end
...
```

Every acceptance criterion and "Must never" line of the planned features is covered by a task. It
also writes a hidden eval for each feature into the issue's folder, where no builder reads it (not at
`light`). The tech lead approves the list.

## 5. Build it: `/build-work`

```
/build-work          # the next open task
/build-work auto     # every open task, after one approval
```

For each task, a test writer writes the tests from the feature pages and proves each one fails.
A builder, who never sees those tests, writes the code; a script runs the project's tests and tells
the builder in plain words which criteria still fail. A floor guard stops the task if anything
skips a test, adds a suppression comment, leaves a stub, lowers a threshold or adds an exception.
Each task ends in its own commit with its tick in `.garura/project/issues/<n>/specs/todo.md`. A task that still fails after
three rounds, or that touches something risky, stops and asks.

Something risky is sign-in, permissions, secrets, payments, a deletion, a data migration, a deploy or anything
`git revert` cannot undo. From `standard` up, that stop comes with a second opinion: the command writes down what it means
to do, a reviewer who is not told why it is right looks for what is wrong with it, and you see the approach, what the
reviewer found and what changed because of it. At `deep` a second, new reviewer then reads the approach again, without
knowing what the first one found. You still say yes once, and no code is written before it, in `auto` too. At `light` the
command still stops, and says that nobody doubted the approach.

## 6. Land it: `/merge-work`

```
/merge-work
```

One command takes the finished work to `main`, with one yes from you.

1. **Nothing is left behind.** A script looks at every file you have not committed. What belongs to this work (the files
   the plan names, what the branch already changed, their tests, the documents, the run's own records) is committed. A
   file nobody can place is shown to you once, before the review, with a proposed answer: commit it, leave it out or
   ignore it. What you leave out is set aside and is back in its place at the end. A file that looks like a secret or an
   environment file is named and stops the run; it is never committed.
2. **It is reviewed**, by the steps of `/review-work` ([below](#review-without-merging-review-work)), unless this exact
   commit was approved already.
3. **When the review asks for changes, it stops** and says what to fix and what to type. It fixes nothing by itself:

   ```
   /fix-work --finding F1,F3
   /merge-work
   ```

4. **You read one page and say yes.** It says what lands, the verdict, what nobody checked, what is owed, and how to roll
   the change back.
5. **It merges**, pulls `main`, deletes the branch, makes sure the issue is closed and checks that your tree is clean.

To merge with a finding as it is, name it and say why: "accept F2 because refunds are switched off until spring".
"Approved" alone accepts nothing. Failing checks and conflicts always stop the merge.

**The rollback plan.** The page says it in short:

```
Roll back when:
- How many bookings are refused, and why? Watch the log `booking_refused` with the error code.
- A test or the build fails on `main` after this merge.

How: `git revert <merge commit>` on `main`, as its own pull request.

The revert does not undo:
- a data migration (`db/migrations/0007_rooms.sql`): not known: decide before you merge how the stored data goes back

How long it takes: not measured. This covers the code and what is named here, not a release.
```

The signs come from "Watching it run" in `.garura/product/arch/DESIGN.md`, else from the change's "Must never" lines. A script reads the
change for what a revert leaves behind: data migrations, deleted or rewritten data, published interfaces, packages,
settings and deployment files. Where nothing in the project says what to do, the plan says "not known: decide before
you merge". After the merge the whole plan, with the real merge commit in it, is in
`.garura/project/issues/42/evidence/rollback.md` and on the pull request, whatever `evidence` is, and `/view-work` says where.
Garura does not deploy, so the plan covers the code, not a release.

## Review without merging: `/review-work`

```
/review-work
```

`/merge-work` does this for you. Run it on its own when you want the verdict and no merge yet.

It checks every task is ticked, pushes the branch and opens the pull request with `Closes #42` (`Issue: PAY-42` when the issues are in Jira, and no number when they are files of the project: on the host it would be another issue's).
A code reviewer, a security auditor and a coverage reviewer read the change at once, each without
seeing the others. The verdict follows a rule: any Critical or Required finding, a floor-guard hit
or an uncovered criterion means changes are requested. It is posted once on the pull request, worst
problem first, and every finding has an id, such as F1.

Two things never block on their own. A match of the mechanical scan is a hint: the reviewers look at it,
and it counts only when one of them reports the same problem. A test that could be stronger is optional:
a test finding must be fixed only when a criterion or "Must never" line has no test that would fail if
it broke.

Files that Garura's own install laid in your project are not reviewed, and the review says how many it left
out. So you can update Garura on a branch and get a review of your own work only.

For each finding that must be fixed, you choose:

- **Fix it.** Say "fix it", or name the findings, then run `/merge-work` (or `/review-work`) again:

  ```
  /fix-work --finding F1,F3
  ```

  The fixes land in the pull request under review, one commit for each finding. The second review checks
  the last findings and the lines changed since, not the whole change again. It says what is fixed, what is
  not and what is new. When you ask for a deeper review than the last one, it reads the whole change again
  and says so.
- **Accept it as it is**, with your reason:

  ```
  /review-work --accept F2 --reason "Refunds are switched off until spring"
  ```

  It no longer blocks the merge and no later review raises it. It stays on the list of what is owed:
  `/view-work` shows it, and so does the sign-off in `/learn-work`. When the finding is a weakened quality
  bar, add the day the acceptance ends, with `--until 2027-03-01`.

## 7. Check it from outside: `/validate-work`

```
/validate-work #42
```

A script runs the hidden eval, step by step, with no agent and no score; it passes only when every
scenario passes. At `light` there is no hidden eval. The verdict then says "not run: hidden tests are off at light" and
names what was checked and what was not; while the hidden tests are off, the project's own tests run once beside any other
check, and a failing suite fails the verdict. Auditors check performance, accessibility and security against `.garura/product/arch/CONSTRAINTS.md`.
The verdict is posted on the pull request or the issue. A failing scenario names its criterion, for
example `fn-cancel-visit/never-1`, and points to `/fix-work`.

## Any time: `/fix-work`

```
/fix-work A patient could cancel another patient's visit by changing the link
```

It files a Bug issue when none exists, cuts `fix/<n>-<slug>`, finds the root cause and shows you the analysis of the fix. After your
yes, which no setting skips, it has the test
writer prove the defect with a test that fails today, has the builder make the smallest fix, and
commits the test with the fix. A report the model does not cover (say, "patients want to pay
online") is a new need and goes back to `/specify-product`.

After a review, the same command fixes a finding, on the pull request's own branch. How it proves the
fix depends on the finding:

| The review says | What `/fix-work` does |
|---|---|
| The product does the wrong thing ("a refund is paid twice") | The same as for any bug: a test that fails today, then the smallest fix |
| A promise has no test, or a weak one, and the code is right | Writes the test, sees it pass, then breaks the line it guards in a throwaway copy and sees it fail there. Your files are never broken, and no product code changes |
| The quality bar was lowered (a threshold, a skipped or deleted test, a silenced check) | Puts it back from git as it was before the change, and runs the floor guard again |

A finding that is unknown, already fixed or accepted is refused, and the reply says why. `/view-work` shows
which findings are still open and, once they are fixed, that `/merge-work` comes next: it reviews the fixes and lands
the change.

## 8. Learn from it: `/learn-work`

```
/learn-work #42 --uat "Signed off. I booked, moved and cancelled visits as a patient and as the front desk."
```

The tech lead, as a sub-agent, reads the commits of the work, then the issue's notes (what was asked and answered, fixes, your corrections, what
the builder noticed but did not touch), then what your project's context says already. It drafts only what is missing there, each lesson as a rule, such as "When a refusal has no quoted message in
the feature page, propose one in design-ux, because the builder will otherwise invent it", and holds the code of your
project to follow. Garura's context tool then says which are worth learning and why; what your decision records or
written standards say already is not. One page shows you of each lesson what is learned, why it is this kind and why the
project should learn it, then where each is written, with a link to its whole text and code, and what was left out with the reason. On your yes, lessons go to the project's context on one of five shelves
(standards, design, domain knowledge, work intelligence, templates), and a choice that is hard to undo becomes a
proposed ADR. When there is nothing to learn, it says so and asks you nothing. To learn from several issues at once, type `/learn-work --issues 42-45`. It leaves the product model alone: a
change of what the product must do goes through `/specify-product`. With `human.learn-work: off` it learns without
asking. With `--uat`, it records the product owner's sign-off on the issue, with what they checked, the QA verdict and
every review finding that was accepted and is still owed.

## Beside the work: `/view-executor` and `/view-orchestrator`

Both open a side panel in Claude Code. Neither starts anything.

**In the session that does the work,** type `/view-executor`:

```
Patients cancel visits online (#14)

✓ Product
■ Spec      5 of 7 done, 1 needs you
· Design
· Code
· Validate
· Run

Needs you
■ Your yes to the model
  May a patient cancel on the day itself?
```

Up, down and Enter open a phase and then a task; Left, Backspace or Esc goes back. When nothing runs, the last line names the next
command: Enter puts it in your prompt, and you send it. When the panel has the phase wrong, type the right one: `/view-executor
design`. For work no command does, Claude names the phase and keeps the tasks.

**In a session of its own,** type `/view-orchestrator` to run all the work of the project from there. The panel shows what the other
sessions do and which of them wait for you, what was reported and what is done. The first time, it proposes an order for the open
issues and asks once which checks count here and what it may do without asking. From then on you say what happens:

| You say | It does |
|---|---|
| "put #24 in Next" | judges how badly it hurts and how much code it changes, and puts it where it belongs |
| "#31 to #36 are one piece of work: visits across clinics" | keeps them together under your words |
| "start #17 and #19" | opens one session for both, which shows you its design before it changes anything |
| "where are we?" | says what waits for you first |
| "land #17" | names the session that has it: your yes to a merge is typed there |

Each of those sessions does its work to its end: it runs the tests, starts reviewers that never saw how the work was made, puts right what
they find, opens the pull request, lands it on your yes and does what follows a merge. While a review runs, both panels show it under its
work: `Review: code reviewer, 4 min`. The order of Next is a recommendation: work that is ready lands though work before it waits for you.
Only work built on code that has not landed waits, and the panel says so: `Needs #17 on main: it is built on its code`.

Nothing starts or lands by itself. A session has one of the two panels, never both. What an issue says is never taken as your yes, and an
issue somebody outside the project wrote starts only after you have read it. The project's checks run a worker's code on your machine, so
you are shown the commands once, when the project is set up.

## How deep to work

`depth` in `.garura/core/config.yaml` is `light`, `standard` (the default) or `deep`. It is a preset: it gives every
setting in the table below its value. You can also set it for one run:

```
/build-work auto --depth light
/review-work #42 --depth deep
```

`light` costs less and is faster, and you give something up for it. `deep` costs more, and is for work where a
mistake is expensive.

| Setting | What it decides | Values | Default | `auto` at light / standard / deep |
|---|---|---|---|---|
| `depth` | the preset for all the others | `light`, `standard`, `deep` | `standard` | |
| `evidence` | what a run writes down about itself, and whether it is checked at the end | `auto`, `off`, `summary`, `full` | `auto` | off / summary / full |
| `checks.fresh-review` | who reads the product model, the UX, the design and the plan with fresh eyes | `auto`, `off`, `risky`, `once`, `twice` | `auto` | off / once / twice |
| `checks.reviewer-thinking` | how hard each reviewer and auditor thinks | `auto`, `low`, `medium`, `high` | `auto` | low / medium / high |
| `checks.code-reviewers` | how many reviewers read a pull request | `auto`, `1`, `3`, `4` | `auto` | 1 / 3 / 4 |
| `checks.test-writer` | whether one builder writes the tests and the code, or a test writer writes tests the builder never sees | `auto`, `same`, `separate` | `auto` | same / separate / separate |
| `checks.hidden-tests` | what the hidden eval covers | `auto`, `off`, `must-never`, `all` | `auto` | off / all / all |
| `checks.quality-bar` | when the checks of `.garura/product/arch/CONSTRAINTS.md` run | `auto`, `basic`, `checkpoint`, `every-task` | `auto` | basic / checkpoint / every-task |
| `checks.quality-guard` | whether a script stops a change that weakens the quality bar | `on`, `off` | `on` | on at every depth |
| `checks.doubt-check` | how often fresh eyes doubt the approach to risky work before its code is written, so that you say yes knowing what they found | `auto`, `off`, `once`, `twice` | `auto` | off / once / twice |
| `checks.test-scope` | which tests `/build-work`'s checkpoints, `/fix-work` and `/review-work`'s reviewers run: those of what the work touched, or the whole suite. Type `--rc` after the command for a release candidate, and the whole suite runs whatever this says | `changed`, `full` | `changed` | changed at every depth |
| `screen-flows` | how `/design-ux` shows you the screens: listed, drawn in text, as wireframes in your browser, or as designed pages there | `auto`, `off`, `wires`, `wireframes`, `designed` | `auto` | wires / wireframes / designed |
| `human.<command>` | whether the command waits for your yes | `on`, `off` | see the config | |
| `models.*` | which model does which job | a model's name | see the config | |
| `build-work.tries`, `fix-work.tries` | rounds before a task that still fails comes back to you | a number | `3` | |
| `merge-work.style` | how a pull request lands | `squash`, `merge`, `rebase` | `squash` | |
| `tracker.platform` | where issues and pull requests are kept | `local`, `github`, `gitlab` | `local` | |
| `tracker.issues` | where the issues are kept, when it is another place | `jira` (`ado`, `linear`: not built yet) | the same as `tracker.platform` | |
| `human.tracker-writes` | you say yes before each write to a tracker that shows it first | `on`, `off` | `on` | |

**Change one thing.** Keep the preset and set what you want different:

```yaml
depth: light
checks:
  hidden-tests: all      # every criterion, though the rest is light
```

What you set wins over the depth, also for risky work, and each run says so in one line. A value or a name the
commands do not know stops the run and names the ones there are. A config from before these values still works:
`doubt-check: on` is read as `once`, and `screen-flows: on` as `wireframes`.

**What is risky is raised, alone.** A feature or a task that touches sign-in, permissions, secrets, money, deletion, or
health or identity records gets the `standard` values at light, for itself: for example, two more reviewers read only
those tasks, and a risky feature gets its own flow as wireframes. Everything else stays light. The command says which part was raised and which word raised it. The settings
about the whole run are not raised by a risky part: `evidence`, `checks.fresh-review`, `checks.hidden-tests`,
`checks.doubt-check`, `checks.quality-guard` and `checks.test-scope`.

**What each value of `evidence` leaves behind.**

| | `off` | `summary` | `full` |
|---|---|---|---|
| A record of the run | none | a short one | everything it read, did, decided and left open |
| A check at the end that every step was done and no agent opened what it may not see | none | one | one, and each decision with the line it rests on |
| What you approved, when and in which words (`evidence/approvals.md`) | kept | kept | kept |
| The product pages, the design, the ADRs, the verdicts, what you accepted | kept | kept | kept |
| The rollback plan of each merge (`evidence/rollback.md`, and on the pull request) | kept | kept | kept |

With no run records, `/view-work` shows when a command was started and says that nothing more is kept, and
`/learn-work` says what it has no record of to learn from.

**How a light build goes.** For each task `/build-work` starts one builder, on the model `models.builder` names. It
asks for what its role must know, writes the tests, runs them and sees them fail, and writes the code until they pass.
One script then wants both results, runs the quality guard, makes the task's own commit and names the next task. The
next task gets a new builder.

**What you give up with `light`.** A mistake in the product model or the plan is found by you, or by the code that
follows it, unless the feature is risky. The tests and the code are written by one builder, so a misreading of the
feature page can end up in both, and there is no hidden eval to find it, also not for risky work: the verdict rests on the
project's own tests and says so. Nobody doubts the approach to risky work before you say yes to it. One reviewer reads
the change, and the comment on the pull request says what nobody looked at. And nothing shows later that each step
was done.

**What stays on at every depth.** The product model, a source behind every rule, tests that fail
before the code exists, the quality guard unless you turn it off, what each agent may never see, and every stop that
waits for you. With the quality guard off, the review, the merge page, `/view-work` and the sign-off say that nobody
looked for a weakened quality bar, and it stays owed.

**The models of the roles that think.** A command only holds the workflow, so it runs on sonnet; the roles do the work on
their own models. Each role that thinks has a model for each step of its job, `models.<role>-<step>`: `ask` when it collects
and hands back what you must settle, `design` when it decides and writes, and `fix` when it puts right what a review, a check
or you found. The roles are the tech lead (`/design-tech`), the product manager (`/specify-product`), the UX designer
(`/design-ux`), the delivery lead and the eval engineer (`/shape-work`) and the defect
analyst (`/fix-work`). Each is opus unless you name another; the install adds the ones your config lacks. An older config's
`models.think` or `models.writer` is left as it is, and nothing reads it.

## Where things are

| What | Where |
|------|-------|
| The product model | `.garura/product/product/` |
| The UX and the technical design | `.garura/product/ux/`, `.garura/product/arch/DESIGN.md` |
| The quality bar | `.garura/product/arch/CONSTRAINTS.md` |
| Decision records | `.garura/product/arch/adr/` |
| The plan of the change | `.garura/project/issues/<n>/specs/plan.md`, `.garura/project/issues/<n>/specs/todo.md` |
| What you approved, each run's record, the rollback plan, the questions, the hidden eval | `.garura/project/issues/<n>/` |
| Your settings | `.garura/core/config.yaml` |
| The list and the notes of `/view-orchestrator` | `~/.claude/work-tracker/`, never in the repository |

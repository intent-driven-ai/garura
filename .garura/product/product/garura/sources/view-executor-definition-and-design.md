# Garura's two panels: `/view-executor` and `/view-orchestrator`

**Part one,** sections 1 to 13: the executor. One session, one issue, its phases and tasks.
**Part two,** sections 14 to 22: the orchestrator. One project, all its sessions, what waits on whom. Added on 2026-12-24.
It is proposed and not approved yet.

# Part one: the executor

Definition and design. Written 2026-12-24. Nothing is built. The product owner named it `/view-executor` on 2026-12-24,
because it does more than show tasks, and the name follows Garura's naming rule. The product owner gives more feedback once
the panel is in use.
The issue is #1199. When building starts, this page is the input for `/specify-product`.

## 1. What it is for

A person has one Claude Code session working on one issue. They type `/view-executor`, and a side panel shows which phase
of the lifecycle the work is in, which tasks that phase holds, and where each task stands. They can start the work with
any Garura command or in plain words. The panel works out where it fits.

Today only `/shape-work` writes a task list, so a person sees tasks only while something is built. For the product, the
spec, the design, the validation and the sign-off, the work happens and nobody sees it as tasks.

## 2. What must always be true

- **Nothing happens until a person types `/view-executor`.** Until then the panel reads nothing, writes nothing and tells
  Claude nothing. When the panel is closed, all of it stops.
- **No command changes.** Every Garura command runs exactly as it does today, with the panel open or closed.
- **`todo.md` is only read.** It stays the working list of `/shape-work` and `/build-work`.
- **The panel has its own files.** It can change many times without touching anything else in Garura.
- **One session, one issue.** It shows nothing about other sessions.
- **It never acts on its own.** It starts no command, answers no question, ticks nothing in `todo.md` and writes nothing
  to GitHub. The most it does is put the next command in the prompt box, when the person asks; the person sends it.
- **It never stops a person.** A skipped phase is shown as skipped, and the work goes on.
- **It never opens the hidden tests.** It shows only whether they were written and whether they passed.

## 3. How work starts

Every piece of work starts with an issue. The panel finds it from the number typed after `/view-executor`, else from the
running command's record, else from the session's name, else from the branch.

| How the work starts | Where the panel puts it |
|---|---|
| A Garura command is typed | In the phase of that command, at once |
| A feature or a need is reported | Product. Next: `/specify-product` |
| A bug is reported | Code, with the report as its Product phase. Spec and Design show "not needed". Next: `/fix-work` |
| Plain words that fit a command | Claude picks the command, and the panel follows it |
| Plain words that fit no command | Claude names the phase and writes its tasks down (sections 4 and 9) |
| An issue that is already under way | In its first unfinished phase, read from what earlier commands left |
| No issue | "No issue yet", in yellow. The session's work still shows, and moves to the issue once there is one |

When `/fix-work` finds that a bug is really a new need, the panel goes back to Spec. When it finds that the design must
change, the panel goes back to Design.

## 4. The first time it opens on an issue: setup

The panel owns its phases and tasks, so the first time it opens on an issue it sets them up. It does this once.

1. **Find the issue.** With none, it asks for the number, shows this session's work, and saves nothing yet.
2. **Read the issue:** its title, and whether it is a feature or a bug.
3. **Look at what is there already:** what earlier commands left, the plan, the pull request, and this session's
   conversation so far.
4. **Give each of the six phases its state,** and pick the phase the work is in:
   - **Clear:** a command is running, or earlier commands left a record. The panel sets the phase itself.
   - **Nothing done yet:** a feature starts in Product, a bug in Code.
   - **Not clear:** the session already works on the issue, and no command did any of it. Claude names the phase and
     writes the tasks down (section 9). The issue's type alone is not trusted here: an issue filed as a bug can be in
     design.
5. **Lay down the tasks:** the usual tasks of the phase the work is in and of the phases to come, with those already done
   ticked. A finished phase keeps one line.
6. **Save** them in the panel's own file, and show them.

Until the phase is known, the panel says "Setting up". A phase that Claude named says "named by Claude". When the phase is
wrong, the person types the right one, `/view-executor design`, and the panel keeps that.

The next time it opens on the same issue, it reads its file and adds only what happened since.

## 5. The six phases and their tasks

Tasks come from three places:

- **Usual tasks** are known before the phase starts. They come from the steps each command already lists.
- **Found tasks** appear while the work runs, because this piece of work needs them: a question, a capability, a build
  task, a review finding.
- **Tasks Claude writes down** are for work no command does.

| Phase | Commands | Usual tasks | Found while working |
|---|---|---|---|
| **1. Product**: what is wanted | `/specify-product`, its start | Open the issue. Keep what the person gave, word for word. | Each interview question. The choice between options, when it is still an idea. The yes to the restated need. |
| **2. Spec**: what the product must do | `/specify-product` | Research the subject. Write the needs. Write the capabilities and features. Write the data. Fresh eyes compare it with what was given. Yes to the model. Yes to the features. | One task per capability. One yes per capability's features. Each open question. Fixing what fresh eyes found. |
| **3. Design**: how it looks, and how it is built | `/design-ux`, `/design-tech` | **Screens:** design them, fresh eyes check them, draw the pages to click through, yes. **Technical:** settle the open areas, write the design, set the quality bar, record the decisions that are hard to undo, fresh eyes check it, yes. | One task per flow. One per open area, such as data or sign-in. One per decision record. |
| **4. Code**: built, reviewed and merged | `/shape-work`, `/build-work`, `/fix-work`, `/review-work`, `/merge-work` | **Plan:** cut the branch, commit the model and the design, split the work into tasks, fresh eyes check the plan, write the hidden tests, yes. **Build:** the tasks of the plan, then all tests and the quality bar. **Review:** open the pull request, the reviews, the verdict. **Merge:** commit what is left, write the rollback plan, yes, merge, clean up. | Each build task and checkpoint, with its size. Each finding that must be fixed. |
| | `/fix-work`, in place of plan and build | Find the cause. Yes to the cause. Write the failing test. Fix the cause. Run the checks. Commit. | A question when the cause needs a decision. |
| **5. Validate**: does it do what was promised | `/validate-work` | Choose the checks. Give the verdict. | One task per check that applies: hidden tests, performance, accessibility, security. Each failure to fix. |
| **6. Run**: in use, signed off, learned from | `/learn-work` | Ship it (no command yet, so a person says when it is done). Collect what happened. Draft the lessons. Yes to the lessons. Save them. The sign-off. | Each decision record. The changelog lines. |

- **The depth decides which usual tasks apply.** At light, for example, there is no fresh-eyes task.
- **Only build tasks have a size** (XS, S or M), because only `/shape-work` sizes work. Older plans may hold an L. Every
  other task shows who it waits on instead.
- **A command's steps are read each time.** When a command gains, loses or moves a step, the panel follows. A new step
  with no short name in the panel shows in the command's own words.

## 6. What each state means

| State | Meaning | Colour |
|---|---|---|
| **In progress** | Its agent or script is running, or it is the first unfinished task of the running command | Purple |
| **Done** | What proves it is there, is newer than the task before it, and the agent that made it has ended | Green |
| **Planned** | Known, and not started | Light blue |
| **Blocked, by the person** | It waits for the person's answer, also when its tries ran out and the person decides what next | Yellow |
| **Blocked, by other work** | It waits for another issue, which another agent works on | Red |
| **Will be blocked** | It cannot start until a blocked task is done | Light blue, hollow |
| **Left out** | The run ended without it, because a setting or the person's answer left it out | Grey |
| **Not needed** | This kind of work skips the phase | Grey |
| **Skipped** | A later phase is done, and this one left no record | Grey |
| **Check again** | It was done, and an earlier phase changed after it | Yellow |

A colour means the same in both panels (section 16).

A page that is only half written never counts as done. An agent's task is done only when the agent has ended too.

A phase is done when its last yes is recorded or, with that stop turned off, when its last task is done. Code is done
when the pull request is merged.

## 7. What a person sees

**No issue yet**

```
No issue yet
Work starts with an issue. Give its number:
/view-executor #14
```

**Spec, while a review runs**

```
Patients cancel visits online (#14)
✓ Product   ▶ Spec       · Design
· Code      · Validate   · Run

SPEC: 4 of 7 done, 3 left, 2 need you
In progress (1)
▶ Fresh eyes compare it with your brief
    reviewer, 4 min
Planned (2)
· Your yes to the model              you
· Your yes to the features           you
Done (4)
✓ Research   ✓ Needs
✓ Features   ✓ Data
```

**Design, waiting for the person**

```
DESIGN: 4 of 10 done, 6 left
Blocked (1)
■ Settle the open areas              you
    3 questions: data, sign-in, hosting
Will be blocked (5)
□ Write the technical design
□ Set the quality bar
□ Record hard-to-undo decisions
□ Fresh eyes check the design
□ Your yes to the design             you
Done (4): the screens
```

**Code, while tasks are built**

```
CODE: ✓ Plan  ▶ Build  · Review  · Merge
Build: 4 of 11 done, left: 3 M, 3 S, 1 XS
In progress (1)
▶ 5 Cancel a visit                   M
    ✓ tests   ▶ code   · commit
Planned (6)
· 6 Free the slot again              M
· 7 Tell the front desk              S
  ... 4 more
Then
· Tests and quality bar
· Review   · Merge                   you
```

**A bug**

```
Reminder sent twice (#22)
✓ Product   – Spec       – Design
▶ Code      · Validate   · Run

FIX: 3 of 6 done, 3 left
▶ Fix the cause
· Run the checks
· Commit the test and the fix
✓ Cause   ✓ Your yes   ✓ Failing test
```

**Between commands**

```
✓ Product   ✓ Spec       ▶ Design
Nothing is running.
Next: /design-ux #14
```

### Moving around in it

The panel has three levels. It opens on the first one.

1. **Summary:** the six phases, each with its state and its count, what runs now, and the next command.
2. **A phase:** its tasks, by state.
3. **A task:** what it is, its state and since when, who does it, what it waits for, and what shows that it is done. A
   blocked task shows the question it asks, with the proposed answer. A build task shows what it delivers, its size, what
   it depends on, and where it stands: tests, code, commit.

| Key | What it does |
|---|---|
| Up and down | Move between the lines |
| Enter, or a click | Open the line |
| Left, Backspace or Esc | Go back one level |
| Esc on the summary | Give the keyboard back to the prompt. The panel stays open |

Two lines do something other than open:

- **"The work is in this phase",** in a phase, sets the phase, as `/view-executor design` does.
- **"Next: /design-ux #14",** on the summary, puts that command in the prompt box. The person reads it and presses Enter.
  A prompt that already holds text is left alone.

- The panel takes the keyboard when it opens, and a click or `ctrl+x tab` gives it back later. Typing text goes to the
  prompt.
- The panel stays where the person is. When the work moves to another phase meanwhile, its top line says so.
- The keys work while Claude works. While Claude Code shows a question of its own, that question has the keys.

## 8. How it knows, with no command changed

The panel only watches what is already there.

| It looks at | It learns |
|---|---|
| This session's conversation | Which command was typed or started, which agent is running and for how long, and the tasks Claude writes down |
| Each command's own step list, `reference/run.yaml` | The usual tasks, and what proves each one |
| The files each command leaves in the issue's folder | Which tasks are done, which page waits for a yes, and what was found |
| `plan.md` and `todo.md` | The build tasks, their sizes, what depends on what, and the ticks |
| The tracker | The issue's title, whether it is a bug, and the state of the pull request |

- **Whether a step is done** is asked of the reader Garura already uses at the end of a run, so the panel and the
  end-of-run check cannot disagree. The panel only asks. It records nothing for the command.
- **Opened in the middle of the work,** it reads the conversation and the files so far and catches up. That is why
  nothing has to listen before it is opened.
- **How often:** it looks every 2 seconds for something new in the conversation or a newer file, and works out the tasks
  again only when there is something. It reads the tracker once a minute.
- **Which folder:** the one the session works in, also after it moved into a worktree. A `cd` during the work changes
  nothing.
- **What the panel shows never reaches Claude or an agent,** so the walls between the test writer, the builder and the
  reviewers stand.

## 9. Work that no command does

The product owner decided on 2026-12-24 that Claude names the phase and writes the tasks when neither is clear.

The panel then gives Claude one short note, once: at setup when the phase is not clear, or later, when work starts that no
command does. While commands do the work, Claude gets no note.

> The task panel is open for this issue, and no Garura command is doing this work. Name its phase: Product, Spec, Design,
> Code, Validate or Run. Keep its tasks in your task list, a few words each, and mark each one as you start and finish it.
> Write no tasks while a Garura command runs.

Claude Code already has that list. The panel copies each task as Claude adds or finishes it, because Claude Code can drop
finished tasks from its own copy.

## 10. Where the panel keeps its notes

- **One file for each issue,** `checkpoint/executor.json`, in the issue's folder of the main checkout. No command reads
  it, git ignores that folder, and it stays when a worktree is removed after the merge.
- **It holds** the kind of work, each phase and its state, each task with when it started and ended, and the tasks Claude
  wrote down.
- **If it is deleted,** the panel builds it again from what the commands left. Only the times and the tasks Claude wrote
  down are lost.
- **The phases, the short names and their order** are in one file of the panel, `phases.yaml`. Changing a phase or a name
  is an edit there, with no code.

## 11. What gets built, and in which order

The panel is a Claude Code plugin that ships with Garura. The install lays it beside the commands. Garura's commands do
not know it exists, and a project without Claude Code gets no panel.

1. **Setup and the phases, live.** `/view-executor` sets itself up on the issue, finds the phase, and shows the usual tasks of all ten working
   commands with their states. Useful on the first day.
2. **The found tasks.** Build tasks with sizes, questions, capabilities, flows, findings.
3. **Plain words and work by hand.** The note to Claude, and the tasks it writes down.

**The name** follows Garura's naming rule, a verb and an object, as in `/view-work`. No rule changes.

**Parts:** the panel itself (what it draws and watches), one read-only script that works out the tasks, `phases.yaml`,
and tests. Outside the panel, only the install changes, so that it lays one more folder.

**Tests** replay recorded runs, one for each command, stopped at each step, and compare what the panel shows. One test
runs a command with the panel open and closed and checks that it leaves the same files.

## 12. What was tried, and what is not known yet

**Tried, by reading only**

- Garura's own reader, asked about a real `/learn-work` run, gave the right state of each step in under 0.2 seconds.
- Five real issues were placed by hand, from what the commands left in their folders. Three came out right from the files
  alone. The other two needed the tracker: a bug whose files do not say that it is closed, and a feature with one
  checkpoint nobody ticked although its pull request was merged. So the panel needs both.

**To test first, before the rest is built**

- That Claude Code loads a panel from the project's own skills folder, also when the session moves into a worktree. Its
  guide says it does; nobody tried it here.
- That the panel catches up correctly in a long session whose conversation was compacted.
- How much of the processor the 2-second look takes.
- That `/view-executor`, typed while Claude is working, opens the panel at once. The guide says a panel's own command can.
- That the keys work as section 7 says. Claude Code's guide says they do; nobody tried it here.

**To settle in the spec**

- Where the panel reads an issue when a project's tracker setting is `local` but its issues are on GitHub, as in Garura's
  own repository. Going by the setting alone, it would not find them.

**Known limits**

- Inside one agent's work the panel sees pages appear, not what the agent thinks about.
- A question asked only in chat, with no page and no command, shows as blocked only when Claude Code itself marks the
  session as waiting.
- Shipping has no command until #1098 (a person ships merged work with one command).

## 13. Scenarios to check it by

- **S1** Given the panel was never opened, when any command runs, then the panel reads and writes nothing.
- **S2** Given the panel is open, when a command runs, then it leaves the same files as with the panel closed.
- **S3** Given no issue, when it opens, then it says so and how to give one.
- **S4** Given a typed `/design-tech`, when it starts, then the panel shows Design within 2 seconds.
- **S5** Given a bug, when it opens, then Spec and Design show "not needed" and the next command is `/fix-work`.
- **S6** Given a feature with an approved spec and no design, when it opens, then it shows Design and names `/design-ux`.
- **S7** Given a run at light, when it shows, then no task appears that light leaves out.
- **S8** Given a page that waits for a yes, when it shows, then that task is blocked, and the later tasks of the same
  command will be blocked.
- **S9** Given a half-written spec, when its agent still runs, then the task is in progress, not done.
- **S10** Given the spec changes after the plan was approved, when it shows, then Design and Code say "check again".
- **S11** Given a merged pull request and an unticked checkpoint, when it shows, then Code is done and the checkpoint is
  named as never ticked.
- **S12** Given work that no command does, when Claude writes its tasks down, then they show in the phase Claude named,
  also after they are finished.
- **S13** Given a command gains a step, when it runs, then the step shows, with no change to the panel.
- **S14** Given an issue whose spec was approved earlier, when the panel opens on it for the first time, then Product and
  Spec are done and the usual tasks of Design are planned.
- **S15** Given an issue filed as a bug and a session that designs it by hand, when the panel opens, then Claude names the
  phase and the panel shows that phase, not Code.
- **S16** Given a phase that is wrong, when the person types `/view-executor design`, then the panel shows Design and keeps it.
- **S17** Given an issue that was set up before, when the panel opens again, then its tasks and times are still there.
- **S18** Given the summary, when the person moves to a phase and presses Enter, then its tasks show; Enter on a task shows
  the task; Left, Backspace or Esc goes back one level each time.
- **S19** Given a person inside a phase, when the work moves to the next phase, then the panel stays and its top line says so.
- **S20** Given an empty prompt, when the person presses Enter on the next command, then it stands in the prompt and nothing
  is sent.
- **S21** Given the panel is closed, when the work goes on, then nothing more is read, and opening it again catches up.
- **Must never:** write to `todo.md`, `plan.md`, a command's files or the tracker.
- **Must never:** open the hidden tests, or show what they hold.
- **Must never:** start a command, or answer for the person.

# Part two: the orchestrator

## 14. What it is for

A person runs a project's work in several Claude Code sessions. They type `/view-orchestrator` in one of them. That session
then runs the work: it keeps the ordered list, starts each piece in a session of its own, checks what comes back and lands
it. Its panel shows, in a few words a line, what is going on now, who has it, what comes next and what landed.

It takes the place of the product owner's local orchestrator and its My work panel, which already work this way. The name
is proposed here and follows the same rule as `/view-executor`.

## 15. What must always be true

- **Nothing opens and nothing is read** until a person types the command.
- **The panel only reads.** The session writes its own list and notes, and nothing of a Garura command.
- **Only this project's sessions.** It never lists another project's work.
- **It builds nothing.** Every change to the project is a worker's.
- **It writes outside this machine** (an issue, a push, a merge) only when the person asked for that, or when the project's
  notes quote their standing yes for that kind of write.
- **It never says a thing is done on a worker's word.** It runs the checks itself.
- **It never answers a worker's question for the person.**

## 16. What a person sees

```
Now (2)   1 waiting on you

Anyone knows where the work stands and what comes next
└ ● Both panels in Garura (#1199)  I C F
      Is the design right, with the orchestrator in it?

What merged work taught reaches the next issue
└ ● /learn-work builds project context (#1198)  I C F
      Revising the design
    └ ○ Run /learn-work on all the work so far  I C F

Drift: the model is behind (3)
✗ Notes kept for work done by hand: no feature (#1196)
✗ Install writes into CLAUDE.md: pages say otherwise (#1196)
✗ /learn-work reads commits and notes: 3 pages are old (#1194)

Next, in order (8)
1. A default product (#1197)  I C F
2. /design-tech writes no real design (#1169)  I C F
   ... 6 more

Done lately (2)
✓ Work always leaves its notes (#1196)
✓ /learn-work needs no pull request (#1194)

Reported lately (7)
Later (3)
```

**Now is a tree with the business intent as its root,** in the words of the model. The issues that serve it stand side by
side under it, each in the colour of its own state, so several can be purple at once. What waits
on an issue is a child of that issue, and moves up by itself when that issue has landed. A tree that holds something waiting
on the person comes first, and the count beside "Now" says how many do.

The product owner set this structure and these colours on 2026-12-24:

| Colour | What it means |
|---|---|
| Pink | The business intent |
| Purple | An agent is working on the issue. A diamond in place of the dot: the orchestrator is finishing it (checks, review, merge) |
| Yellow | The issue waits on the person |
| Red | The issue is blocked by another agent's work |
| Light blue | It is next in the queue |

On each issue's own line stand three letters: I for intent, C for capability, F for feature. Each letter has its own colour:
green when the product model holds that part, red when it does not. Now, Next and Later use the same form. The drawing above
cannot show the colours: there, the F of #1199 and of #1169 is red and every other letter is green. The opened work says the
same in words.

Then come **Drift** (red, section 17), **Next** (light blue), **Done lately** (green), **Reported lately** (grey, the latest 7, red only when critical)
and **Later** (grey). Sessions are read every 2 seconds and the tracker every minute.

**Moving around** works as in the executor. Enter on a piece of work opens it: the business intent, the whole question it
asks, the session's name, what waits for it, and its phase with the count, such as "Code, 4 of 11". The phase comes from the
issue's folder, so the worker does not have to have its own panel open.

## 17. How work is tied to the product model

Work is done on features. A feature belongs to a capability and serves a business intent. The panel shows how much of that
the model holds for each piece of work:

| What the model holds | I | C | F |
|---|---|---|---|
| Intent, capability and feature | Green | Green | Green |
| Intent and capability | Green | Green | Red |
| Intent only | Green | Red | Red |
| Nothing; the work stands under "No business intent" | Red | Red | Red |

Any red letter is a gap. A gap never stops the work. When an issue names several features, all of them must be in the model
for the F to be green.

### Where an issue's features are written

An issue names its features, and nothing more: the model says which capability and which intent each one belongs to. Every
one of the 319 features in Garura's model says both.

| Written by | Where | What it names |
|---|---|---|
| Whoever files the issue, or the orchestrator when it takes the issue in | One line in the issue: `Serves: garura fn-check-lessons` | The features. When there is none yet, the capability or the intent the work would belong to: `Serves: garura cap-view-work` |
| `/specify-product`, as today | The approvals in the issue's folder | The capability |
| `/shape-work`, as today | The plan, on each task's "Covers" line | The features |
| `/fix-work`, as today | Its analysis of the cause | The feature. It lasts only while the fix runs: git ignores that file, and the commit does not name the feature |

- **No command changes for this.** The line in the issue is the one new thing. It covers the time before any command ran.
- **The orchestrator writes that line** when it files an issue or takes one in. It proposes the features, and writes the line
  after the person's yes, because that is a write to the tracker. Until then the panel shows a gap, and never a guess.
- **The later record wins:** the plan, then the cause of a fix, then the approvals, then the line. When the line says something
  else than the plan, the opened work shows both.
- **A command writes the line one day.** #1162 (a confirmed feature that is not built yet gets its work item at once) makes
  `/specify-product` file the issue of each feature it confirms. The product owner decided that on 2026-12-16 and has not yet
  asked for it to be built. With it, a feature's issue starts with the right line.
- **The panel looks each part up in the model as it stands now,** in every product of the repository. The product is part of
  the line, because two products can hold the same id. A part that was dropped counts as missing.
- **An issue whose features serve two intents** stands under the one most of them serve. The other shows when the person opens
  the work.

**What there is today.** No open issue has the line. The orchestrator matched the listed issues itself. When the panel moves
into Garura, it shows those matches once as one list, and after the person's yes it writes the line in each issue.

### Drift: what landed and the model does not say yet

Work is never stopped for a gap, so some of it lands before the model knows it. Drift is the list of that work. It stays
until the model has caught up.

| | A part is missing | A page is out of date |
|---|---|---|
| What it is | The work landed, and its feature, capability or intent is not in the model | The feature is there, and its page still says how it worked before |
| Who puts it in | The panel, by itself, when work with a gap lands | The orchestrator, when it checks the work before it lands: it reads the pages of the features the work names, and notes each page the change makes untrue |
| Who takes it out | The panel, by itself, when every named part is in the model | The panel, by itself, when each noted page was changed after the work landed |

- **Nobody takes a line out by hand.** A line leaves when the model changed, and the model changes only through a command and a
  person's yes.
- **A page that is changed without being put right** would leave the list too early. The command's own review is what guards
  against that.
- **Garura's script that finds outdated pages is no source for this list.** On Garura's model it names 285 pages, because it
  counts every cited line that moved, and it takes 35 seconds.

**`/learn-work` clears it.** The product owner decided this on 2026-12-24. The person types `/learn-work`, it finds what the
model does not say yet, and on the person's yes the model is put right. The lines then leave by themselves.

Today `/learn-work` cannot change the model: it writes lessons, decision records and changelog lines. So it needs that change,
which is work on `/learn-work` and not on the panels. Until it is there, `/specify-product` puts the model right.

## 18. How it runs the work

The way of working comes over from the local orchestrator:

1. **Start:** read the list and the notes, and check them against the branches, the sessions and the issues. In a new
   project, look first, then show the person a proposed order, the checks, and what it may do without asking.
2. **Hand out:** look whether another worker changes the same files, write the brief, start the worker in a session the
   person can see. The worker shows its design and waits for a typed yes.
3. **Check:** read the change against what was agreed, have it reviewed with fresh eyes, run every check on the branch as it
   would land.
4. **Land,** when it may: merge, do what follows, clean up, update the list.
5. **Tell the person:** what waits on them first and what it holds up, then next, then done.

In Garura it uses Garura's own commands where they fit: `/review-work` for the fresh eyes and `/merge-work` to land. For work
with no plan that waits for #1155 (review and merge take a fix that has no plan). Until then it lands such work the way the
project's notes say.

## 19. Where it keeps its list and notes

In the person's Claude Code profile, outside the repository, as today: one list and one page of notes for each project. They
hold the person's own words and session ids, which do not belong in a repository that may be public. The list and notes that
are there now carry over as they are.

## 20. How the two panels fit together

| | Executor | Orchestrator |
|---|---|---|
| Looks at | One session, one issue | All sessions of one project |
| Shows | Phases and tasks | Pieces of work and who has them |
| Its session | Does the work | Hands it out, checks it, lands it |
| Its own file | In the issue's folder | In the person's profile |

They share the reader that works out phases and tasks, the colours, the keys and the tests. A session is one or the other:
typing `/view-executor` in the session that orchestrates says so and opens nothing. Opening one never opens the other.

The orchestrator shows one person's sessions on one machine. What the agents of a whole team do is Argus's part.

## 21. Order of work, and retiring the local one

1. The shared parts and the executor's phases (section 11, step 1).
2. The orchestrator: the panel and the way of working come over, with titles read from the product model.
3. The executor's found tasks and work by hand (section 11, steps 2 and 3).
4. **Retire the local orchestrator and My work,** once Garura's has taken one real piece of work from its brief to its
   landing and the person says yes. A project without Garura then has no orchestrator. Today only Garura's own project uses
   the local one.

**To settle in the spec: which need this serves.** The nearest business intent in the model is "Anyone knows where the work
stands and what comes next". It says it must not write anything while it shows the work. Both panels keep a file, and the
orchestrator also starts and lands work. So by its own rule the orchestrator serves no business intent today.
`/specify-product` has to write that need first.

## 22. Scenarios for the orchestrator

- **S22** Given it was never typed in this session, when work goes on, then nothing is read and nothing opens.
- **S23** Given work that waits for other work, when the other has landed, then it moves up by itself.
- **S24** Given a chain that holds something waiting on the person, when it shows, then it comes first and the count says so.
- **S25** Given an issue that names features which are all in the model, when it shows, then it stands under the intent they
  serve, in the model's present words, and its I, C and F are green.
- **S26** Given an issue that names nothing, when the orchestrator takes it in, then it proposes the features and writes the
  line only after the person's yes. Until then the panel shows a gap.
- **S27** Given an issue that names a capability with no feature, when it shows, then its I and C are green and its F is red, and the work can still go on.
- **S28** Given a worker that is done, when the orchestrator checks it, then it is purple with a diamond until it has landed.
- **S32** Given two issues that serve one intent, when they show, then both stand side by side under it, each in the colour of
  its own state.
- **S33** Given an issue that another agent's work holds up, when it shows, then it is red and stands under that work.
- **S29** Given the list and notes of the local orchestrator, when Garura's opens for the first time, then they are there.
- **S30** Given the session that orchestrates, when `/view-executor` is typed, then it says so and opens nothing.
- **S31** Given two products that both hold a bi-1, when an issue of the second one shows, then its title is the second
  product's intent.
- **S34** Given work whose feature is not in the model, when it lands, then it stands in Drift by itself.
- **S35** Given a line in Drift for a missing feature, when the model gains that feature, then the line leaves by itself.
- **S36** Given a line in Drift for a page that is out of date, when that page is changed after the landing, then the line
  leaves by itself.
- **Must never:** show a feature, a capability or an intent that nothing written names.
- **Must never:** list another project's sessions.
- **Must never:** call work done before its own checks ran.
- **Must never:** answer a worker for the person.

## Appendix: every command step, and where it shows

The ten commands list 125 steps today. 94 become tasks or part of a task. 31 are Garura's own housekeeping, such as
fingerprints and run records, and show only when they fail.

| Command | Step: what the panel calls it | Housekeeping |
|---|---|---|
| `/specify-product` | input: Keep what you gave. model: Write the needs, features and data. map: Map what the product does today. map-stop: Your yes to the map. capabilities: Write each capability. review, second-review: Fresh eyes. stop: Your yes to the model. features: Your yes to the features. | check, record |
| `/design-ux` | design: Design the screens. no-surface: Say why there is no screen. flows: Write each flow. wires: Draw the screens in text. review, second-review: Fresh eyes. pages-to-open: Draw the pages to click through. stop: Your yes to the screens. | fingerprint, check, record |
| `/design-tech` | design: Write the technical design. bar: Set the quality bar. review, second-review: Fresh eyes. stop: Your yes to the design. | fingerprint, check, record |
| `/shape-work` | docs: Commit the model and the design. plan: Split the work into tasks. review, second-review: Fresh eyes. eval: Write the hidden tests. stop: Your yes to the plan. | snapshot, guard, check, mark, record |
| `/build-work` | stop: Your yes to build them all. Inside each task: approach, doubt, second-doubt, risky-yes, red or light-red (tests), code or light-green (code), setup, guard and outside (checks), commit. bar, full-suite: Tests and quality bar. | tasks, record |
| `/fix-work` | report: The report, word for word. analysis, guard-analysis: Find the cause. approach, doubt, second-doubt: Plan a risky fix. risky-yes, stop: Your yes. red, light-red, guard: Write the failing test. fix, light-green: Fix the cause. restore: Put the quality bar back. scope, floor, suite, full-suite: Run the checks. | finding, freeze, record |
| `/review-work` | accept: Record what you accepted. pull-request: Open the pull request. review: Code review. more-reviewers: Security and test reviews. second-reviewer: Second code review. verdict: Give the verdict. stop: Your look at the verdict. post: Post the verdict. | precheck, body, inputs, scripts, guard, record |
| `/merge-work` | files: Commit what is left. files-yes: Your word on files nobody can place. review: the Review part. ready: Check it is ready. plan: Write the rollback plan. stop: Your yes to the merge. accept: Record what you accepted. merge: Merge. clean-after: Clean up. | clean, need, record |
| `/validate-work` | plan: Choose the checks. functional: Hidden tests. own-tests: The project's own tests. performance, accessibility, security: one task each. verdict: Give the verdict. stop: Your look at the verdict. post: Post the verdict. | names, record |
| `/learn-work` | collect: Collect what happened. lessons: Draft the lessons. stop: Your yes to the lessons. propose: Save the lessons. changelog: Update the changelog. decisions: Draft the decision records. uat: Your sign-off. | check, record |

Six tasks have no step in any command, so the panel sees them another way: the issue and the branch exist, the research
an agent asked for is on file, the open areas are on the page that asks about them, the decision records are in their
folder, and the fix has its commit.

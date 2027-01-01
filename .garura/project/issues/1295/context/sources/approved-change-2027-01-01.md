# How the change is made: what the product owner approved on 2027-01-01 ("yes, approved.")

The new text of `core/components/commands/learn-work/reference/ice.md` is approved-ice-2027-01-01.md beside this file, word for word. It is approved: write it as it is. It has two scenarios, S1 and S2.

**The command.** The order of its steps stays: collect and draft, judge, one page, the yes, write, close. Its steps are written anew around S1 and S2. The tech lead takes the place of the lessons analyst in every step. Only the commits of the work and the issue's short-term context are collected for lessons. Comments on the pull request are no source. Review verdicts and accepted findings are read for the UAT sign-off only. A person may also name a range of issues, beside one issue, a range of commits and a range of pull requests.

**The sub-agents.** The tech lead gets two more jobs: finding the lessons, and drafting the decision records after the yes. For these jobs only it may read the issue's notes that the script collected. The lessons analyst is deleted, with its settings and its limits.

**The skills.** author-lessons gets a step that reads the project's context and finds the gaps; today it says "never leave a lesson out because something may say it already". It drafts only what is missing. It keeps the six categories and checks that each lesson is in the right one. author-decision does not change.

**The context tool.** It compares a lesson with the project's own context, decision records and written standards, and no longer with Phoenix context. A practice that one issue showed is learned at once: nothing waits for a second issue.

**The repair of #1246 (one known lesson stops a whole run), a commit of its own, before the rest.**
- A section may be named by the title of its page, alone or with its heading, when it was shown for this very lesson; capitals and spaces do not matter; a heading alone names nothing.
- Two sections with that title were shown: for a lesson that is known already the nearest one is named, because nothing is written; for an outdated section none is, and that lesson counts as not judged.
- A lesson with no usable answer comes back as not judged, with the reason, beside the verdicts of the others. It is not written, gets no decision record and is named on the page under "Not learned, and why".
- One lesson not judged and none of the others worth learning: no page; the closing line names it and the run closes as done. It does not say that there was nothing to learn.
- No lesson judged at all: the run stops and says so, and no verdict is kept.
- The judge is not asked a second time for the lesson it could not judge.
- The change of the tool's answers is a new minor version of its contract, in core/tools/context/contract/.

**The tests.** S1 and S2 are two tests from start to end, with a stand-in for the model. Before the work lands both are also run once with the real tech lead and the real judge. Tests of a script stay where the behaviour stays (secrets, names, the yes, the sign-off, the submission to Phoenix context). Tests of behaviour that goes are removed with it, and the plan names them.

**What else it reaches.** The settings and the installer's list of roles, the docs, the limits of agents, and a new decision record, proposed, that amends ADR 089.

**Only the test files the change touches are run, through ramp_tests.py with the files named; the whole suite belongs to a release.**

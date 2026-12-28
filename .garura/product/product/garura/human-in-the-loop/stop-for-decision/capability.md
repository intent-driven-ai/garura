# Capability: Decide what matters on one page, and choose which stops the project needs

Serves: bi-32

You want Garura to do the work, and to decide yourself only at the points that matter [9]. At each one you read one page, written so that you understand it at first reading [11], and answer it in your own words; Garura keeps your answer [2] [4]. Switches let your team choose which commands stop: a team doing small, low-risk work can turn a command's stop off [3] [9]. Some yeses are always asked, whatever the switches say: the approach to risky work, an answer from the web or a model (Q21) [8] [9], and a repository's set-up command (A54).

**For:** a person who approves, in the coding agent at the project; a team that sets the switches [1] [3].
**Out:** what each command's page holds and what its yes confirms (C1 to C13); proving at the end of a run that the page was shown and the words typed (C19); depth and evidence (C20).
**Recommended, not built, approved:** record every skipped stop (R56); keep what is owed as one list (R57); list the yeses always asked (R58); answer a stop in a review tool (R59).
**Never:** records an answer with no checked page of this run; takes a reply that decides nothing for a yes; skips a stop whose switch is on [5] [6] [7].

## Rules

- The defaults: on for /specify-product, /design-ux, /design-tech, /shape-work, /merge-work and /learn-work; off for /build-work, /fix-work, /review-work and /validate-work [3].
- The page has five parts, in order: what you approve, what changed since last time, assumptions that matter most, open questions, full files; none is blank [2].
- The page has no limit of length: nothing on it is cut, and nothing is left off it, because of its length [10]. It never hides something that the yes writes [12].
- Every open question stands on the page in full; only one that another page of the run asks may be named instead [10] [2].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Set a command's stop|team|the command, on or off|the stop waits, or is skipped|none|
|Check the page of a stop|the product|the page drafted, the open questions|the page kept, with its questions|a part missing or blank: "the page has no part '## <part>'"; a question incomplete: "<id> has no '<part>' line"; a question left off: "<id> is open and is not on the page"; a question only named: "<id> is only named, and no other page asks it: show it in full"; a file named first: "'What you approve' names the file <file>: say it in the person's words and link to it under Full files"; a dead link: "the link <target> leads to no file"|
|Record the answer at a stop|the product, for the person|the person's words as typed|the answer, with who and when|it decides nothing: "That reply decides nothing; ask again with what each choice changes."; no checked page: "No answer was recorded: <why>. Write the page, show it and ask again."|
|Skip a stop|the product|nothing|the skip|the switch is on: "human.<command> is on, so the stop waits for the person; it cannot be skipped."|
|Move early approvals to the issue|the product|nothing|each approval in the issue's own file|none|

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] document: garura:README.md:112-113
- [2] code: garura:core/components/commands/_shared/stop_page.py:8-43
- [3] code: garura:core/config.yaml:154-168
- [4] code: garura:core/components/commands/_shared/approvals.py:1-13
- [5] code: garura:core/components/commands/_shared/run_check.py:629-641
- [6] code: garura:core/components/commands/_shared/run_check.py:169-170
- [7] code: garura:core/components/commands/_shared/run_check.py:624-625
- [8] code: garura:core/components/commands/_shared/run_check.py:41-46
- [9] person: statement-2026-12-18-c18.md:1
- [10] person: statement-2026-12-28.md:2
- [11] person: statement-2026-12-28.md:5
- [12] person: statement-2026-12-28.md:8

# Capability: Give each role the practice and project knowledge its work needs

Serves: bi-29

Each role asks the context tool for what its work needs; a person or a script finds, searches and reads the three tiers [1] [2] [3].

**For:** an agent at work; a person at a terminal, or a command's script [1] [2].
**Out:** C15, C16, C17 and C19.
**Recommended, not built, approved:** a page out of date named before it is used (R50); the coding tool's own memory held to a written rule (R52).
**Never:** reads another issue or a waiting draft; writes into Phoenix context [4] [5].

## Rules

- A lookup goes short-term, then project, then Phoenix context, and stops at the first that answers [6] (proven by [7]).
- A role is given sections, never a page or a place [8].
- A tier out of reach, or a finder that could not run, is an error, never "nothing found" [9] [10].
- Only accepted decision records are read, as R4's rejection says [11].
- A finder request takes at most 60 seconds and 0.25 US dollars by default [12].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Ask for what the role needs|agent|role, work, project, kinds, questions, search|what a role was given|the finder could not run: "The finder could not be run, so nobody looked: <why> This does not mean that nothing was found."; a search other than the three: "The request does not match the contract: <why>"|
|See what the role holds|agent|role, issue|what a role was given|it cannot be read: "What the role <role> was given in issue <n> is kept in a file that is not whole: <why>."|
|See what the context offers|agent, person|role|the list of what the context offers|a tier out of reach: as in Find or search the tiers|
|Find or search the tiers|person, script|pattern or words, issue, tier|places or lines, tiers looked in, the one that answered|both one tier and every tier: "Ask for tier or every_tier, not both."; short-term context with no issue: "Short-term context is one issue's context: a lookup without an issue cannot ask for it."; a tier out of reach: "<tier> context cannot be reached at its setting."|
|Read lines|person, script|tier, path, first and last line|text, fingerprint, version|another issue's path: "Short-term path <path> is outside issue <n>; short-term context is that issue only."; no such file: "<tier> context has no file <path>."; past the end: "<path> has <n> lines; asked <start> to <end>."|
|Copy a run's pages|script|command, issue, pages|the pages gathered for a run|a page the run must have is in no tier: "/<command> stops here. It must have <page> (<why>), and no tier of the context holds it. Put the page into this project's context, under the same path (the folder core/context inside .garura), or into the global context, and run the command again."; a tier out of reach: as in Find or search the tiers|
|Download Phoenix context|product|its source|the copy of Phoenix context on the machine|it failed: "Phoenix context is not on this machine, and downloading it failed: <reasons>."; no approved version: "Phoenix context has no approved version at <ref> (not a git repository, or no such commit)."|
|See whether each tier can be reached|person|nothing|each tier, reachable or not, and its version|no settings: "The context tool has no settings: set CONTEXT_SETTINGS, or CONTEXT_SHORT_TERM_ROOT, CONTEXT_PROJECT_ROOT and CONTEXT_PHOENIX_ROOT."|

Messages as the code words them.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/asking.py:5-16
- [2] code: garura:core/tools/context/context.py:5-10
- [3] document: answers-c3-2026-12-16.md:1
- [4] code: garura:core/tools/context/context.py:336-346
- [5] code: garura:core/tools/context/context.py:48-52
- [6] code: garura:core/tools/context/context.py:38-46
- [7] test: garura:core/tools/context/test_context.py:60-86
- [8] code: garura:core/tools/context/local_finder.py:18-20
- [9] code: garura:core/tools/context/context.py:77-80
- [10] code: garura:core/tools/context/model.py:13-14
- [11] code: garura:core/tools/context/library.py:13-15
- [12] code: garura:core/tools/context/context.py:102-103

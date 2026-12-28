# Capability: Learn while the work runs, into the right context, with guardrails

Serves: bi-30

What the work learns while it runs goes into the right context, with guardrails [1]; /learn-work (C10) learns after the merge, from code, tests and history.

**For:** a researching agent; the command that asked a person; a person or a script [2] [3].
**Out:** C10, C14, C16, C17 and C18.
**Recommended, not built, approved:** a review tool (R53); R54, a blocking update that holds the work, is rejected.
**Never:** gives a draft or an undecided answer to anyone; writes to the wrong tier or Phoenix context [4] [5].

## Rules

- The right context: an answer counts first in its own issue, reaches the project's context only when kept, and other projects only as a rule submitted to Phoenix context's reviewer (C17) [1] [6].
- The guardrails: the web or the model counts only on a person's yes, a person's words at once; each step up is reviewed, by a person or Phoenix context's reviewer (keeping: R33); who approved and when is kept [1] [7].
- Only the asking command decides; no agent approves, keeps, raises, decides or writes [8] [9].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Hand over an answer from outside|agent, command|issue, role, question, answer, source, addresses, who, what it replaces|the answer from outside|from the web with no address: "An answer from the web comes with the address of each page that was opened and read."; who said it, or what it replaces, wrongly given: "The words of a person come with who said them (by) and, when they correct something, with what was asked or proposed before (instead_of). No other answer has either."; no address, another source or nobody named: "The request does not match the contract: <why>"|
|Approve or refuse an answer|command|answer id, who, the person's words|the answer from outside, approved or refused|no such update: "No context update <id>."; no answer: "<id> is no answer from outside."; decided already: "Context update <id> is <state>, not waiting: a person decides an update once."|
|Keep an answer for the project|person, script|answer id|the answer kept for the project|not approved: "<id> is <state>: only an answer a person approved goes further."; no such update: as in Approve or refuse an answer|
|Raise a context update|script|issue, what is missing, target tier and place, draft, its source, sources, who asks, whether it blocks|the context update|outside its issue: "An update to short-term context goes in its own issue: <place> is outside issue <n>."; where updates are kept: "<place> is where context updates are kept, not where an answer is written."; not a page a lookup reads: "An update to project context is a page (.md) inside <folder>/ that a lookup reads: <place> is not."; research to the project: "Research a person has not seen goes to short-term context first: an update to project context is drawn from the context or said by a person."|
|List the context updates|person, script|a state, or none|the context updates|none|
|Decide a context update|command|id, approve or reject, who, their words, session or review tool|the context update|no such update: as in Approve or refuse an answer; decided already: as in Approve or refuse an answer|
|Write an approved update|command|id|the context update, applied, and what was written|written already: "Context update <id> is already applied."; not approved: "Context update <id> is <state>: only an update a person approved is written."; its place changed: "<place> changed after the update was proposed; propose again from the current text."|

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/tools/context/learning.py:3-19
- [2] code: garura:core/components/commands/_shared/handoff.py:106
- [3] code: garura:core/tools/context/context.py:25-27
- [4] code: garura:core/tools/context/updates.py:5-16
- [5] code: garura:core/tools/context/updates.py:120-125
- [6] code: garura:core/tools/context/library.py:324-329
- [7] code: garura:core/tools/context/learning.py:124-129
- [8] code: garura:core/components/commands/_shared/handoff.py:64-65
- [9] code: garura:core/components/commands/_shared/handoff.py:1689-1692

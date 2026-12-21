# Capability: Offer a lesson of the project to the shared Phoenix context

Serves: bi-30

A project offers what it learned to every project as a rule for Phoenix context's reviewer to accept or refuse [1] [2].

**For:** a tech lead with /learn-work; an agent that learned a rule; a person or a script at a terminal [3] [4] [5].
**Out:** C10, C14, C15 and C18.
**Never:** writes or merges into Phoenix context; submits a rule that names the project, a person or a client; lets a lookup read a draft [2] [6] [7].

## Rules

- A rule says when it holds, what to do, because of what and how it came about; it may say what must be decided and point to pages of Phoenix context [8].
- It rests on an approved answer, a person's correction or a worker's finding, the web or the model, and says which, never who [9] [10].
- A rule from the web or the model goes on only with a person's yes in the project [11].
- A rule may go to the reviewer from the issue, before the project's context holds it (Q20) [9] [12].
- Merged is approved; closed is refused, with the reviewer's last comment; a refused rule may be drafted again [2] [13].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Show the lessons as rules|person|lessons named, or none|each lesson as its rule, with its problems|a page that is no lesson: "<page> is not a lesson in the project's context. The lessons there are: <lessons>."|
|Submit the chosen lessons|person|lessons named, who, their words|what went, and what was refused and why|no plain yes, or nobody named: "Nothing was submitted: it needs a plain yes and who said it (--by)."; a lesson that names somebody: "it names <name>; a rule of Phoenix context names no project, client or person"; a lesson that lacks a part: "the page does not say <parts>"|
|Word an approved answer as a rule|person, script|answer; or title, when, do, because|the rule, drafted|not approved: "<id> is <state>: only an answer a person approved goes further."; lacks a part: "This is no rule yet: it does not say <part>. Say it in your own words and draft it again."; names somebody: "The draft holds the name <name>. A rule of Phoenix context names no project, no person and no client. Say it without the name and draft it again."|
|Draft what a worker learned|agent|role, title, when, do, because, source, what it rests on|the rule, drafted|a part missing: "A rule with no approved answer behind it needs role, title, when, do, because, source and rests_on, and a link when it rests on the web."; names somebody: as in Word an approved answer as a rule|
|Submit a rule|person, script|rule, who said yes|the rule, submitted, with its link|not a draft: "The rule <id> is <state>: only a draft is submitted."; from the web or the model with no yes: "The rule <id> rests on the web or on what a model knew: it goes further only with a person's yes (by)."; names somebody: as in Word an approved answer as a rule; the repository refuses or is out of reach: "Phoenix context's repository did not take it: <its words>"|
|See what became of each rule|person, script|nothing|each rule, its state and the reviewer's reason|none|

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/learning.py:12-16
- [2] code: garura:core/tools/context/submissions.py:10-15
- [3] code: garura:core/components/commands/learn-work/SKILL.md:118-127
- [4] code: garura:core/components/commands/_shared/handoff.py:108
- [5] code: garura:core/tools/context/context.py:28-31
- [6] code: garura:core/tools/context/rules.py:164-172
- [7] code: garura:core/tools/context/learning.py:18-19
- [8] code: garura:core/tools/context/rules.py:5-24
- [9] code: garura:core/tools/context/learning.py:177-189
- [10] code: garura:core/tools/context/rules.py:51-52
- [11] code: garura:core/tools/context/learning.py:217-221
- [12] document: garura:README.md:101-102
- [13] document: garura:core/tools/context/README.md:364-365

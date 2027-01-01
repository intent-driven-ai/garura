# Context tool

The one way context is found and updated. Today it works on folders. Later it calls a
server in Griffin. What calls it does not change when that happens, because it only ever talks to this tool, through the
contract in `contract/v6.json`. In a run of a command, only the context-gatherer agent and the commands'
scripts call it; every other part reads the copies it makes (ADR 039, section 3).

This folder holds the contract (version 5), sample answers, the check that keeps them in
step, and the tool: `context.py` (with `pull.py` for the Phoenix side, `gathered.py` for
the pages of a run, `search.py` with its words in `vocabulary.md` for the short list, `updates.py` for context updates, `citations.py` for decision records, `asking.py`
with the finder behind it for what a worker asks, and `learning.py` with `rules.py` and `submissions.py` for how the context learns). It answers every command in the contract:
`health`, `find`, `search`, `read`, `gather`, `propose`, `updates`, `decide`, `apply`, `cite`,
`citations`, `offers`, `ask`, `have`, `gaps`, `prepare`, `trace`, `used`, `answer`, `approve`, `refuse`, `keep`,
`rule draft`, `rule submit` and `rule status`.

An install puts the tool in the project's Garura folder, in its tools folder, with its
settings beside it. Agents run it from the project's root folder.

`GUIDE.md` is the short context guide every session loads: what a part that reads copies must do, then, for
the gatherer, the three tiers, how to find and gather, raise a context update and keep a trace. An install puts it where the host tool
loads it for every agent, with `{tool}` replaced by the tool's path.

## Running the tool

```
python3 context.py health
python3 context.py search --issue 657 --pattern "reset link" --ignore-case --max 20
python3 context.py read --issue 657 --tier phoenix --path knowledge/domains/user-management.md --start 1 --end 5
python3 context.py find --request '{"issue": 657, "glob": "**/user-management.md"}'
```

Each request field is a flag, or the whole request is one JSON object (`--request`). Each
answer is one JSON object per line. A request the contract does not allow is refused with
`bad_request` before any context is read.

The tool learns where each tier lives from one source: the JSON file `CONTEXT_SETTINGS` names,
else these environment variables, else `settings.json` beside `context.py` (an install writes
it, so an agent in an installed project runs the tool with no settings of its own). Places in
a settings file are relative to that file.

| Setting | Environment | What |
|---|---|---|
| `short-term` | `CONTEXT_SHORT_TERM_ROOT` | The folder that holds one folder per issue |
| `project` | `CONTEXT_PROJECT_ROOT` | Project context's root: the project's Garura folder. Only its `project_folders` are Project context. If the short-term folder or the tool itself sits inside one of them, that part is still not Project context |
| `project_folders` | `CONTEXT_PROJECT_FOLDERS` | The folders inside that root that are project context, in lookup order: a list in a settings file, a comma list in the environment (default `core/context`, then `product/product/{product}`, the model of the product the work is on: the lookup's `product`, else the one the issue's run kept in `product_file`, else the only product folder; a model kept directly in `product/product` is read there). Nothing else in the root is project context |
| `product_file` | `CONTEXT_PRODUCT_FILE` | Where the product an issue's work is on is kept, inside the issue's short-term folder (default `checkpoint/product.json`, which a command's `start` writes) |
| `phoenix` | `CONTEXT_PHOENIX_ROOT` | Phoenix context's git repository: one place on the machine, shared by every project (an install names `~/.phoenix/core/context`). When nothing is there, a copy in the folder's old name, `~/.phoenix/core/memory`, is used where it is |
| `phoenix_source` | `CONTEXT_PHOENIX_SOURCE` | Where Phoenix context is downloaded from. When its place is empty, the first command that needs Phoenix context downloads it there. When the address does not answer, the repository's other name is asked (`phoenix-context`, which was `phoenix-memory`) |
| `phoenix_ref` | `CONTEXT_PHOENIX_REF` | Phoenix context's approved version (default `origin/main`) |
| `updates_dir` | `CONTEXT_UPDATES_DIR` | Where an issue's context updates are kept, inside its short-term folder (default `review/context-updates`). A lookup never reads them: a draft is used only once a person approved it and it was applied |
| `citations_file` | `CONTEXT_CITATIONS_FILE` | Where an issue's decision records are kept, inside its short-term folder (default `context/citations.jsonl`). A lookup never reads them: an agent never decides from its own earlier decision |
| `decisions` | `CONTEXT_DECISIONS_ROOT` | The folder of the project's decision records, `<arch>/adr` (`product/arch/{product}/adr` in the project's Garura folder, the product filled in as for `project_folders`). Only the accepted ones are read. When it is not set, `ask` and `offers` say that no decision was read |
| `finder` | `CONTEXT_FINDER` | Where the logic behind `ask` runs: `local` (default), or the address of an API, which is not built yet and says so |
| `finder_model` | `CONTEXT_FINDER_MODEL` | The model that picks, once for each request (default `sonnet`; `haiku` is twice as fast and a tenth of the price, and picked the wrong page much more often) |
| `finder_prepare_model` | `CONTEXT_FINDER_PREPARE_MODEL` | The model that `prepare` uses (default `haiku`) |
| `finder_search` | `CONTEXT_FINDER_SEARCH` | The search `ask` uses when the caller names none: `full` (default), `shortlist` or `quick` |
| `finder_seconds` | `CONTEXT_FINDER_SECONDS` | The longest one request may take (default 60) |
| `finder_budget` | `CONTEXT_FINDER_BUDGET` | The most one run of the model may cost, in US dollars (default 0.25) |
| `finder_cache` | `CONTEXT_FINDER_CACHE` | Where the list of what Phoenix context holds is kept on this machine (default: the folder `.context-finder` beside Phoenix context) |
| `rules_to` | `CONTEXT_RULES_TO` | The repository a rule is submitted to: an address, or a full path on this machine (default: `phoenix_source`, else the copy at `phoenix`) |
| `project_names` | `CONTEXT_PROJECT_NAMES` | Names of the project and its clients that a rule may never hold, beside the ones the tool finds itself: a list in a settings file, a comma list in the environment |
| `engine` | `CONTEXT_ENGINE` | `folder`, the only engine built. A server engine is one setting away |

Three rules the folder engine keeps:

- **Phoenix context arrives on first use.** An install brings no context. The first command
  that needs Phoenix context and finds its place empty downloads it from `phoenix_source`,
  whole or not at all, and never waits for a password. If the download fails, the answer is
  `tier_missing` for Phoenix context, with the reason. `health` only reports; it never
  downloads.
- **The old names still lead to it.** The repository was called `phoenix-memory` and the folder
  `~/.phoenix/core/memory` before both were renamed (#1103). The tool asks the address in its settings
  first, and only when that is refused the other name; it says on stderr which one it used. A copy in the
  old folder is used where it is and is never moved: a move could pull the folder from under a person who works in it, and
  a project with an older Garura on the same machine would download a second copy. The environment names
  that start with `MEMORY_` are still read when the `CONTEXT_` one is not set.
- **Phoenix context is the only home of practice pages.** Garura's source and its install carry none. When
  Phoenix context cannot be reached, every lookup that needs it answers `tier_missing` with the reason, and
  nothing stands in for it. A page it lacks is named as missing only after Phoenix context was brought up to
  date once in the request. The pages an older install laid on the machine, and the `shipped` setting that
  named them, are no longer read.
- **Phoenix context is read only at its approved version**, the commit `phoenix_ref` names. A
  change reaches Phoenix context when a person approves it outside Garura; until then — on a
  branch, or edited on disk — the tool does not read it.
- **Nothing is copied up or into the project's own context.** The tool never copies a file
  from Phoenix context into project context (ADR 039). What it copies is the pages of one run, into the
  issue's short-term context (`gather`), and a lookup never answers from such a copy. A project needs only the part that matters to it — checkout, not all
  of commerce — so its project context is built separately, by `initialize` and by promotion.
  The next lookup for the same thing goes up to Phoenix context again, until then.
- **What a run finds out is written to short-term context.** That is where the pages gathered for a run, an issue's context updates,
  the answers from outside and the decision records go. A context update with the target tier `project` is the one update that
  writes project context: `/learn-work` raises one for each lesson of merged work, and `apply` writes it to a page inside
  `core/context` only after a person approved it. Three commands write the project's own long-term context, each on purpose:
  `keep`, `rule draft` and `rule submit` (and `rule status`, which keeps the state it read). `used` adds to one file of counts there. No command writes Phoenix context: a rule gets there
  only when its reviewer merges it.

`pull.py` holds the Phoenix side: the download on first use, the approved version, its files
and their text. It has no command line of its own.

## The three tiers

| Tier | What it holds |
|---|---|
| `short-term` | One issue's own context: its plans, specs and context, the questions asked of a person and the answers, context updates and decision records. A lookup reads only the issue the work is on. Every write lands here, except a lesson a person approved in `/learn-work`, which goes to project context. |
| `project` | **project context** — the project's own context, in two folders read in this order: `core/context`, then the product model of the product the work is on (`product/product/<name>`), which is part of project context, not all of it. It holds what was built for this project from the part of Phoenix context it needs, and what people promoted. |
| `phoenix` | **Phoenix context** — the global context, holding everything. Its own git repository until Griffin serves it. |

The tool learns where each tier lives from its settings, never from a fixed path. A tier with
no setting, or one it cannot reach, is an error (`tier_missing`) — never "nothing found".

## The lookup order

`find` and `search` look in **short-term**, then **project**, then **Phoenix** context, and stop
at the first tier that has an answer. So the lowest tier answers whenever it can, and Phoenix
context is reached only when the lower tiers have nothing. Inside project context, `core/context`
answers before the product model. A lookup never stops a piece of work because project context
does not hold something: the tool goes a level up and finds it.

A lookup names the issue the work is on, when there is one. Short-term context is read only in that issue's
folder (`<issue>/`), never in another issue's. Otherwise another issue's old notes would answer
first, and project and Phoenix context would never be reached. For example, an agent that searches
for "commit message" must not stop at another issue's old fix notes; it goes on to the commit rule
in project context. A read of another issue's short-term path is refused (`bad_request`), and so
is a glob or path that steps outside its tier (`../613/**`).

A lookup with no issue has no short-term context: it goes Garura, then Phoenix context. This lets
work look things up before its issue exists. Asking for short-term context without an issue is
refused (`bad_request`).

- `tier` asks one tier only.
- `every_tier` looks in all three and does not stop at the first answer. `answered_by` is then
  the first tier in the lookup order that has a result. Asking for `tier` and `every_tier`
  together is an error (`bad_request`).

A lookup never skips a tier. If it reaches a tier with no setting, or one it cannot reach, it
fails with `tier_missing`. "Never stops a piece of work" means a piece project context does not
hold is found a level up — not that a tier may be passed over.

An empty answer — `answered_by: null`, no hits — means no tier it looked in holds it (with no
issue, short-term context is not looked in). That is the cue to raise a context update. Agents never fill the gap from the model or the web on their own.

## The commands

Every request is a JSON object. On the command line its fields are the flags (`search --pattern
"checkout" --max 20`); on a server they are the request body. Every answer is a JSON object
with `ok`, `contract_version` and `command`.

**Finding context**

| Command | What it does |
|---|---|
| `health` | Reports each tier: reachable or not, folder or server, and its version. The install check calls this. |
| `find` | Finds files by name pattern, in the lookup order. |
| `search` | Searches the text of files, in the lookup order, and returns each hit with its tier, file and line. |
| `read` | Reads exact lines of one file and returns them with a fingerprint of the text. |
| `cite` | Records a decision and its trace in the issue's short-term context: the question, the answer, who decided, the play, and the steps the agent took, in order — each with what it looked for, what it found, and its source (tier, file, lines, fingerprint). It reads every source first: one that is gone is `not_found`, one whose text changed is `changed`. The record keeps each source's exact text, the context version, and up to 3 lines around it. A decision from an approved context update names it (`from_update`), and the update's written file is the source of a step. |
| `citations` | Lists an issue's decision records (optionally one play's). With `--check`, reads every step's source again: a record with no trace (`no_source`), a source that is gone (`source_missing`), and a source whose text changed (`source_changed`, with the lines now and the lines around them) are each a problem, named by its step. |

**Updating context**

| Command | What it does |
|---|---|
| `judge` | Says of each lesson of merged work whether it is worth learning, and why: `new`, `out-of-date` (with the section of project context that says what is no longer so), `already-said` (with where), `seen-once` (work intelligence one issue showed; kept in that issue's `context/seen-once.json` until another shows it), `not-a-lesson`, or `not-judged` (the model gave no answer for it that can be used; `why` says what was wrong, and the others keep their verdicts). It compares each with the project's own context, with Phoenix context, and with the accepted decision records and the written standards in the folders the request names (`records`, `standards`, from the project's root); never with the product model, because what the product does is no lesson. Only the project's own context can be out of date: a lesson against a record or a standard is `new` and says so. A lesson that belongs on another shelf comes back with that shelf, and `moved` says why. One model call for all of them, which may name a section by the title of its page; when nobody judged any of them, as without a model, it is refused. It writes no page (`judging.py`) |
| `propose` | Raises a context update, kept in the issue's short-term context, aimed at it or (for `/learn-work`'s lessons, drawn from context or said by a person) at a page inside project context's `core/context`; never at Phoenix context. It says what is missing, a drafted entry, where the draft came from (`person`, `web`, `model` or `context`), and whether it blocks the work. Nothing in it is used until a person approves it. |
| `updates` | Lists context updates, optionally only those with one status. |
| `decide` | Records a person's word on a waiting update: approve or reject, who, their exact reply, and where they decided (`review-tool`, or `session` — typed in a session that records it, until the review tool is built). Only a person decides, one update at a time. |
| `apply` | Writes an approved update to its target: the issue's short-term context, or, for target tier `project`, a page inside `core/context`. An update no one approved is refused (`not_approved`). |

**Asking for what a role needs to know** (see the next section)

| Command | What it does |
|---|---|
| `offers` | Says which kinds of context are held and the subjects of each, and which searches `ask` has. |
| `ask` | Gives a role what it needs to know for a piece of work, as the sections that fit, in their own words. The caller may say which search it wants. It runs a model at most once, and not at all for a quick search or when the issue already holds the answer. |
| `have` | Gives back what a role was already given in this issue. |
| `gaps` | Says which subjects are offered for this kind of role and project and are not yet held in this issue. |
| `prepare` | Works out, once for each version of Phoenix context, which pages and which rules cannot both be followed, and which question a page is an answer to. It also makes the search words of each page. It runs a model over all rules and takes minutes, so it is run when nobody waits. |
| `trace` | For a person or a check: says where a section, a side of a conflict or an option came from, and whether its source still says it. |
| `used` | For a command's script, when the work is finished: counts what a role really used of what it was given. |

**Learning from what a project found out** (see "How Phoenix context learns")

| Command | What it does |
|---|---|
| `answer` | Hands over an answer found with the model or on the web, for a question that came back unanswered. It waits for a person. With `--source person` it is what a person said was right, and it counts at once in their project. |
| `approve`, `refuse` | Records what a person said about a waiting answer: who, when and, if given, why. |
| `keep` | Puts an approved answer in the project's long-term context. |
| `rule draft` | Writes a rule that other projects can use: from an approved answer, or in the words of a worker that learned something while it worked. |
| `rule submit` | Hands the rule to the reviewer of Phoenix context. |
| `rule status` | Lists every rule of this project with its state, and the reviewer's reason when it was refused. |

A context update moves through `waiting` → `approved` or `rejected` → `applied`.

## Asking for what a role needs to know

A worker, such as the agent that builds or the one that reviews, says what its role is, what the work is and what
the project is, and is given the sections that fit, in the words they were written in. It is never given a whole page, a path or a file name (#1108).

```
python3 context.py offers --role tech-lead
python3 context.py gaps   --issue 12 --role builder --work "let patients book a visit" --project "a Java 21 service with Spring Boot"
python3 context.py ask    --issue 12 --role builder --work "let patients book a visit" --project "a Java 21 service with Spring Boot" \
                          --want engineering-practices,technical-standards,project-decisions --question "How is a visit cancelled?"
python3 context.py have   --issue 12 --role builder
python3 context.py trace  --id c12-3f0a9c1d2e4b
```

The kinds are `engineering-practices`, `technical-standards`, `domain-knowledge`, `templates` and `project-decisions`.

**What comes back from `ask`**

| Field | What it says |
|---|---|
| `rules` | The rules for choosing that hold for this project and bear on this work, in their own words: what to do, because of what, when the rule holds, how it came about and the subjects it points to. One with `decides` says what must be decided or asked there, and stands first for a role that plans |
| `sections` | Each with its `id`, its `subject` and `heading`, its `text` as it was written, its `kind`, where it is `from` (`this-issue`, `this-project` or `phoenix`) and its `version`. `follows` names the accepted decision it follows from; `new_decision` is true when that decision is not there or not accepted. `only_if` names the way it holds for, when a person still has to choose between two. `disputed` holds its rules that clash with another one. `led_by` names the rules for choosing that led to it; an option of a choice has it too |
| `conflicts` | Two statements that cannot both be followed, and when each holds, in the words of its page. A person settles it |
| `choices` | What a person has to choose, when a question asks for it: one choice for each thing to decide (`back end`, `front end`, `structure`, `where it runs`), with two options or more. It gives every option that is held, with when it fits and when it does not. The tool never chooses. `new_decision` is true until a decision is accepted |
| `unanswered` | The questions nothing answered, then what the work itself asks for and nothing held rules on |
| `missing_facts` | Facts about the project that were not given and that would change the answer |
| `notes` | What was left out and why |
| `cost` | The model, how often it ran, US dollars, seconds and tokens |

**How it finds: a model picks, a script answers.** `finder.py` is the seam: a request goes in and an answer comes out, and nothing
above it knows where the logic runs. `local_finder.py` is the home built today.

1. Once for each version of the context, `library.py` cuts every page into its sections, as they are written, and reads when the page applies and when
   it does not, from the front matter, the headings or the paragraph at the top. `prepare.py` works out the facts that take judgment: which pages are
   two ways to do the same, which two rules clash, which question a page is an answer to and, for a page about a structure (one deployment, many services),
   which of its sections keeps that structure whole. It points at rules and labels them, and rewords none.
2. For a request with the search `full` (the next section tells the other two), the model runs once (`model.py`, through Claude Code, with no tools, no settings and no session). It reads an outline, which is the titles,
   when each page applies and the headings, and the rules for choosing. It answers with the names of the rules that hold and of the sections that fit.
3. A script returns those rules and sections.

`ask` never rewrites what the context holds. A model words something only in `rule draft`, because passing an answer on to every project is a request of its own.

A new page is found with nothing else to do, when it says at its top when it applies and when it does not, and when its headings say what stands under them.

**What the script sees to**

- The model writes nothing a worker follows, so it can invent nothing. A name it gives that does not exist is nothing.
- At most twelve sections come back. Up to two pages that the work is about may give several; any other page gives at most two.
- The place a link leads to is taken out of a section, and where a section names another page, the title of that page stands instead. Nothing else in it changes.
- This issue's notes come first, then this project, then Phoenix context.
- Of this issue it reads the ticket, the questions put to a person and their answers, and the updates a person approved. It reads nothing else there, so the
  hidden eval, a waiting draft, a review's findings and another agent's answer stay out of reach.
- Of the project's decision records only the accepted ones count. A page that belongs to a technology or a cloud is used when the project names it or an accepted
  decision does, and then says which decision it follows from. Otherwise it is an option, or it is left out and `notes` says so.
- Whoever designs, builds or reviews (`tech-lead`, `builder`, `code-reviewer`) always gets a section of each page about the technology the project names or has decided on.
  For a structure it is the section with the rules that keep it whole.
- A structure counts as taken on when an accepted decision says so, in its own words, or when the request does. The model names the decision and the script checks that it is accepted.
  Nothing is given from a page about a structure nobody took on, and `notes` says so. This needs `prepare` to have run for this version.
- With no technology named in `project`, only what holds for any technology is given, and `missing_facts` says so.
- When the model cannot be run (no `claude` command, no login, the time limit, the budget cap), the `quick` search answers instead. The
  answer says `degraded`, with the search asked for and the reason, and a note says the plain word search answered; it is kept as a quick
  answer nobody judged, so a later full ask tries the finder again. Only when that search fails too is the ask refused with `finder_unavailable`,
  and the ask is kept with no sections and `unanswered_because`. A command's stop page names each such ask. It never looks like "nothing found".
- Of this project's pages the model sees the title and the names of the sections only. Past `finder_nearer_most` of them (40), the word
  search keeps the ones that fit best and a note names the rest.

**What is kept.** Each answer is kept in `<issue>/context/asked/<role>.json` with the source of each section. The same role that asks the same
thing again is answered from there and no model runs; when it asks one more question, only that question is looked up. When a person accepts a
decision, or an answer is added to the issue, the next request is looked up again. A lookup never reads this folder.

**The list on the machine** is made from Phoenix context's approved version and kept for a day. It is renewed only by a
request that starts new work, never by one in an issue that was already given something.

## The three searches

The caller of `ask` says which search it wants with `--search`, and it works as asked. `offers` lists them, so a caller learns them from the tool.

| Search | What happens | Good for |
|---|---|---|
| `full` (default) | A model looks over everything that is held and picks | New work, a choice to make, or when you cannot name what you need |
| `shortlist` | A search by words makes a short list, and a model picks from it | Work whose topics you can name, in a context too large to show a model whole |
| `quick` | The first sections of that short list, the best first. No model runs | A fast look at one clear subject |

```
python3 context.py ask --issue 12 --role builder --work "let patients book a visit" --project "a service of a clinic" \
                       --want technical-standards --search quick --topic "booking" --topic "free times" \
                       --facts technology=Java 21, industry=health, region=France, size=a team of three
```

- `--topic` is a subject the work touches, in one to three words, as often as needed. `shortlist` and `quick` look for each one. `full` does not need them, and they are kept with the answer all the same.
- `--facts` says what the project is: `technology`, `industry`, `region` and `size`. A fact counts in every search as if it stood in `--project`.
- The answer says which search gave it (`search`) and whether a model judged it (`judged`). The same request with another search, or with other facts, is asked anew. A new topic is looked up alone.
- A quick answer holds at most twenty sections, two of each of the first two pages and one of each other page. No model judged them, so every question comes back under `unanswered`, and `notes` says that the
  one who asked must judge. A script gives a rule only when it can see that the project meets each condition, and names the others in `notes`. It offers a choice only when a question names it, such as "which back end".
- Measured on 2026-12-14 with 98 pages, over 13 requests: `full` and `shortlist` gave everything the sample scenarios ask for, `full` in 7 seconds for 1.2 cents and `shortlist` in 6 seconds for 2.5 cents. `full` is
  cheaper because the model's cache holds its outline, which costs 8 cents when nobody asked for an hour. `quick` took a tenth of a second and nothing, and gave all that was asked for in 5 of the 13.
- What a role may see is the same in all three. They start from the same entries, so the notes kept from a role, drafts, the hidden eval and proposed decisions are in none of them.

**How the short list is made** (`search.py`)

- It ranks by words (BM25) over five fields with weights: title, when it applies, headings, search words and text. It runs no model and does not guess by likeness.
- Each topic is a search of its own, and so are the work, the role, each question and each accepted decision. The lists are joined by place, so what several of them find comes first.
- What says that it is for another technology, region, industry, size of team or role is left out, and `notes` says what and why. What says nothing about it stays.
- `vocabulary.md` holds the words that mean the same or belong together, and which region, technology or industry lies in which. A person can add to it, and the index follows.
- `prepare` has a model give each page and rule a line of search words, once for each text. They are kept beside the list and go when the page changes.
- What a found page names comes along one step, and then what this role used in at least two finished works. Both stand below what the words found.
- The page a rule points to is always on the list, and so is each page about a structure once the project has decided something.
- The index of Phoenix context and of each project is a small file in `finder_cache`. What an issue holds is only ever in memory.

**What a role used.** When a run of a command is whole, its script tells the tool with `used` which parts the role weighed or rested its work on. The tool counts them for that role in
`learning/used.json` of the project's long-term context, once for each piece of work. No lookup reads the file.

`test_searches.py` tests the three searches. `test_search.py` holds two sets of requests with the pages the short list should find, and a floor for both.

## How Phoenix context learns

Phoenix context has two layers. The raw layer is its pages. Beside it, the folder `choosing` holds the rules for choosing: what a project of a certain kind, industry,
region or size must do. That folder does not exist until the first rule is approved, because no rule is written up front. Each one comes from a project that had to find something out.

**A rule** is one small file:

```
---
when:
  industry: "banking"
  region: "..."
decides: "front end"
points_to: "<a page of the raw layer>"
---

# What the rule is called

## Do
What to do, with every limit and number.

## Because
The law, the risk or the experience behind it.

## How it came about
When a person approved it, and the sources that were opened.
```

- Every condition under `when` is optional and may have any name: `product`, `industry`, `region`, `size` or another fact. `points_to` stands there only when the rule points to a page, or to several with commas between them.
- `decides` stands there only when the rule says what must be decided or asked in a situation, and not what the right answer is, such as "when the front end is open, decide rendering, app shape, SEO and the number of front ends".
  It names the areas. For a role that plans (`tech-lead`, `planner`, `product-owner`, `designer`) such a rule comes first, and for `back end`, `front end`, `structure` and `where it runs` the options that are held come with it.
- The finder reads all rules in the one call it makes. It decides by meaning which ones hold: a rule for a country holds for a company in one of its cities, and never for one in another country.
- A rule that holds and that the work does not seem to need is named in `notes`, so nobody has to guess that it exists.
- A project may have rules of its own, in the folder `choosing` of its long-term context. One with the same file name as a rule of Phoenix context takes its place. When two with other names settle the
  same point, the finder is told to take the nearer one.
- A project that still holds the approved answer is not also told the rule that was made of it.
- The text of a rule is data. Whatever it says, the finder only answers with names, and a script checks each name.

**From a question to a rule**

```
python3 context.py answer  --issue 12 --role tech-lead --question "Where may the data of customers be kept?" \
                           --answer "Keep it inside the country. ..." --source web --link https://...
python3 context.py approve --id mu-20261214-001 --by "<the person>"
python3 context.py keep    --id mu-20261214-001
python3 context.py rule draft  --id mu-20261214-001
python3 context.py rule submit --id where-customer-data-is-kept
python3 context.py rule status
```

1. **An answer from outside waits.** `ask` says what is `unanswered`. The worker researches it and hands the answer over, with the address of each page it opened and read. An answer with no such
   page says so in its own text. Until a person says yes, `ask` and `have` never give it.
2. **A person says yes or no.** The tool records who and when. It cannot know that a real person said it. So the command that asks the person is the only one that may call `approve` and `refuse`,
   and an agent never does. No setting skips this step.
3. **The project keeps it.** With `keep`, a later issue of the project gets the answer with no research and no new yes.
4. **It becomes a rule.** A model words the approved answer, or the caller gives `--title`, `--when`, `--do` and `--because` and no model runs. A script refuses a draft that says no "when", no "do" or no
   "because". It also refuses one that holds a name of the project, a person or a client. It knows the names in `project_names`, the project's folder, the address of its repository, the people in
   its history, the people who approved answers, and the names the model saw while it worded the rule. It cannot know a client that nobody named, so a person reads a draft before it is submitted.
5. **It is submitted.** `rule submit` makes a branch with that one file in the repository that `rules_to` names, and one pull request from it: through `gh` when the host is GitHub, and `glab` for any
   other host. With a plain repository on this machine the branch is all. The main branch is never written, and the project never merges its own rule. `submissions.py` is the one place that knows this, so an API
   can take over later. A submission can be seen by others, so the command asks the person before it calls this.
6. **The reviewer decides.** `rule status` reads the answer back: merged is `approved`, closed is `refused` with the reviewer's last comment as the reason. A refused rule can be drafted again. In a plain
   repository, a branch that was taken away is `refused`, with no reason.

A rule counts from the moment it is merged. A machine sees it when it makes its list of Phoenix context again, which is at most a day later. The machine that submitted it sees it at the next piece of work after
`rule status` read the approval.

**What a person corrects.** When a person says that a question was asked wrongly, or answers it in another way than was proposed, the command that heard them hands it over:

```
python3 context.py answer --issue 12 --role tech-lead --question "Front end: rendering, app shape" --answer "<what they say is right>" \
                          --source person --by "<the person>" --instead-of "<what was asked or proposed before>"
```

It is approved at once, because a person's own words need no further yes in their project. It is kept, drafted and submitted like any other answer. The rule says that a person corrected this, and never who. A worker
never hands over words as those of a person; the run check finds one that does.

**What a worker learns while it works.** The tool only stores and finds. The worker notices what was missing, and saves it in one call, so that the next one in its role gets it:

```
python3 context.py rule draft --role code-reviewer --title "..." --when sign_in="with a code" --do "..." --because "..." --source finding --rests-on "<what was found>"
```

`--source` is `finding`, `web` (with `--link`) or `model`; a rule made of an approved answer or a correction has `--id` in their place. It is a draft of the project, which no lookup and no request reads, so no other role learns of it.
A draft that rests on the web or the model is submitted only with a person's yes: `rule submit --id <rule> --by "<the person>"`.

**What a project needs is not kept as a list of its own.** It was built and measured on 2026-12-14, and taken out. Six requests gave the same rules with the list and without it, because the finder reads
all rules in its one call anyway. The list cost one more run of the model and would miss a rule that was approved after it was made. It is worth building when there are too many rules for one call:
then it can say which ones to read.

## When no tier answers

1. The agent finds the answer by research — the web or the model may draft it — and raises it
   with `propose`, in the issue's short-term context. Every update drafted by research lands there. It says whether it blocks the work: the rest of the work goes
   on unless it does.
2. A person approves or rejects it, one update at a time, in the review tool (`decide`). Until
   that tool is built, the person types the decision in a Claude Code session that records
   their exact reply (`decided_in: session`). Nothing in it is used before that.
3. The approved answer is written to the issue's own short-term context (`apply`). The work then
   decides from context, and cites it.
4. Nothing moves up by itself. An answer handed over with `answer` goes up with `keep` and the `rule` commands, when a command or a
   person asks for that. A lesson of merged work goes up on the person's yes in `/learn-work`, as an update to project context. Until an
   answer is promoted, another issue does not find it, and may ask again. That is expected.

## What every answer carries

- **Every piece of text** the tool returns — from `read`, a `search` hit, a trace step's source —
  carries its tier, file, lines and fingerprint. A file list from `find` carries tier, file and
  version.
- **Paths** are relative to the tier's root and use forward slashes. A path never starts or ends
  with a slash, and never holds `..`, a `.` segment, an empty segment or a control character, so
  one file has one spelling. What a lookup hides (waiting drafts, decision records, and an
  issue's short-term context inside project context) is decided on the file a path reaches, so
  another letter case or a link reaches nothing hidden.
- **Fingerprint** — `sha256:` and 64 hex characters, taken over the exact text returned or
  cited. When a file changes, an old citation's fingerprint no longer matches, so a stale
  answer can be seen.
- **Version** — for Phoenix context, the repository's commit. For the other tiers it may be
  empty.

## How a request reads

- `glob` is shell-style: `*` within one folder, `**` at any depth, `?` one character.
- `pattern` is an extended regular expression, as `grep -E` reads it — or plain text when
  `fixed` is true.
- `read` reads from `start` (default the first line) to `end` (default the last). `end` before
  `start` is `bad_request`; lines outside the file are `out_of_range`.

## The answer rules

The check holds every sample to these, beyond its shape:

- A request the contract refuses is answered with `bad_request`, never with an answer: `tier`
  with `every_tier`, a `read` with `end` before `start`, and a `read` of a short-term path
  outside the issue.
- `looked_in` lists the tiers looked in, in the lookup order.
- `answered_by` names a tier only when that tier has a result, and is empty only when nothing was
  found. With `every_tier`, `looked_in` is all three tiers.
- "Nothing found" (`answered_by: null`) only after every tier was looked in — or just the one
  asked for. A shorter `looked_in` with nothing found is a silent skip, and fails.
- Without `every_tier`, the lookup stops at the first tier that answers, and every result comes
  from that tier.
- Every short-term path in an answer starts with `<issue>/`, the issue the request named.
- `read` answers the tier, file and lines asked (from line 1 to the last line when not given).
- A fingerprint is the sha256 of the exact text it travels with.
- A context update agrees with its status. `waiting` has no decision yet. `approved`, `rejected`
  and `applied` carry the person, their reply and the time. An update applied to Phoenix context
  carries its commit.
- An update to short-term context names its issue, and its path is in that issue's folder.
- An update drafted from the web or the model goes to short-term context. No update goes to Phoenix context.
- `propose` answers `waiting`, with what was asked exactly as given.
- `decide` answers `approve` as `approved` and `reject` as `rejected`, with the person and their
  reply exactly as given.
- `apply` answers only `applied`, and writes to the update's own tier and path.
- `updates` with a status lists only updates with that status.

## Errors

| Code | When |
|---|---|
| `settings_missing` | The tool has no settings at all. |
| `tier_missing` | A tier has no setting or cannot be reached. |
| `bad_request` | The request does not match the contract, or reads a short-term path outside its issue. |
| `not_found` | The file or update named does not exist. |
| `out_of_range` | The lines asked for are outside the file. |
| `not_approved` | `apply` on an update no person approved: it is waiting or was rejected. |
| `wrong_state` | `decide` on an update that is not waiting, or `apply` on one already applied. |
| `changed` | The target changed after the update was proposed, or a source `cite` was given no longer says what its fingerprint says. |
| `finder_unavailable` | The model of the finder could not be run, and the quick search that answers in its place failed too, so nobody looked. The message says why. |
| `finder_not_built` | The setting `finder` names the address of an API, which is not built yet. |
| `not_a_rule` | A draft of a rule lacks a part, or holds the name of the project, a person or a client. The message says which. |
| `not_submitted` | The repository of Phoenix context did not take a submission, or could not be reached. When the branch was made and the pull request could not be opened, the branch is taken back. |
| `unreadable` | An issue's decision records hold a line that is not a whole record (a cut-off write or a hand edit). The answer names the file and line; other issues are not stopped. |

## What is not context

- **Learned checkpoint answers.** The record of past checkpoint approvals is a checkpoint
  tool, not context. It holds "approved or not" for a kind of change and cannot answer a
  question. A person's answers to questions are kept in the issue's short-term context, and
  move up only by promotion (ADR 039).
- **A play's own working files.** The files a play hands from one of its steps to the next,
  inside one run, are read and written directly. Only context lookups go through the tool. The
  tool can still find those files later, as short-term context.

## Rules for this folder

- Nothing here names a path inside a project or imports code from outside the folder, so the
  folder can move to Griffin as it is.
- Python standard library only, Python 3.10 or newer. No installs. `ask` also needs the `claude` command, logged in.
- The contract changes only by a new version. A minor version (5.1) only adds — a new allowed
  value or an optional field — keeps `contract_version` and every 5.0 request and answer valid;
  anything else is a new `vN.json`. Version 5.4 (#1108) adds `offers`, `ask`, `have`, `gaps`, `prepare` and `trace`, then `answer`, `approve`, `refuse`, `keep`,
  `rule-draft`, `rule-submit` and `rule-status`, and the errors of the finder and of the rules. Version 6 (#1166, `contract/v6.json`) has
  `ask` answer from the quick search when the finder cannot run, and say `degraded`; `finder_unavailable` now means both searches failed. Version 6.1 (#1198) adds `judge`; version 6.2 (#1271) lets it take the folders of decision records and standards, and version 6.3 (#1248) says in `moved` why a lesson belongs on another shelf; version 6.4 (#1246) says `not-judged` of a lesson nobody could judge, and no longer refuses the others with it. Version 5.6 (#1108) lets `answer` take the words of a person, and lets a rule say what must be decided (`decides`), point to several
  subjects and be drafted by a worker. Version 5.1 (#662) adds `decided_in: session` and lets `cite`
  name the applied update a decision rests on. Version 5 is `contract/v5.json` (#661, ADR 039:
  the tool never copies a Phoenix file — `read` writes nothing, and `pull` and `pulled` are
  gone; project context is its folders, `core/context` then the product model; every write goes to
  short-term context). Version 4 (#659: `cite`
  records a decision with its trace — steps in order, each source read first and kept with its
  text, version and the lines around it; `citations` lists an issue's decision records and checks
  every step's source again, naming the step; decision records and waiting drafts are never
  found by a lookup). Version 3 (#658: every
  context update lands in short-term context, an update says whether it blocks, a person decides
  each one in the review tool, and a used file is never saved over a different project file).
  Version 2 (#657: lookups without an issue, globs that never step outside their tier, Phoenix
  context read only at its approved version, context that is used is saved) and version 1 are
  kept as they were, as history.

## Checking the contract

From this folder:

```
python3 contract/check_contract.py
python3 contract/test_check_contract.py
python3 test_context.py
python3 test_pull.py
python3 test_finder.py
python3 test_learning.py
```

The first checks every sample in `contract/samples/` against the contract's shapes and its
answer rules, checks that every sample in `contract/samples/broken/` fails, and checks the
folder's boundary: no path into a project, the framework's source or a home folder, and no
import from outside the standard library or the folder. It prints a JSON report and exits 0
when all hold. The second tests the check itself. `test_context.py` tests the tool, and puts
every answer it gives through the same contract check. `test_pull.py` tests the Phoenix side. `test_finder.py` tests `ask` and its neighbours with a made-up model, so no test costs anything. `test_learning.py` tests how the context learns, with a throwaway repository and made-up clients of the code hosts.
None of them needs the network.
All need Python 3.10 or newer.

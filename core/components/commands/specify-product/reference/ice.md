# specify-product: what it must do and never do

## Intent

- **Goal:** turn what a person gives (a brief, a document, plain words, a change, or the code, tests and documents of a product that exists) into a product model they trust as the record of what they asked or what the product does, and that a builder can start from without asking again: business intents, features with Intent, Context and Expectation, `DATA.md` and an Actions table per capability.
- **Limits:**
  - The command holds the workflow: the steps, the stops and the checks. The product manager does the work.
  - It writes what the product must do and for whom, never how to build it, and only the features a source asks for or a stated need requires.
  - Every rule, number and limit cites the source line that says it (a line of a document, of the code or of a test, or the person's answer) or carries an assumption tag.
  - A decision the person states is applied, not held open; what it replaces becomes a stub.
  - It asks once, all questions together, except in interview mode, refine mode, and from code (once for each capability). From code, what the code does and what a document asked for are never mixed up: every disagreement goes to the person.
  - What a person has to read stays short: one page at each stop, and size limits on the pages behind it.
  - A proposed answer names what it rests on; with nothing behind it there is no proposal. It confirms nothing without the person's explicit yes.
- **Fails if:**
  - a page names a technology, a framework, a vendor, a database or an endpoint;
  - a number or rule is stated as fact with neither a source line nor an assumption tag, or a claim from code has no file and line;
  - a line only a document says is stated as built, or a suspected defect is written as fixed rather than as the code behaves;
  - a live page still states a rule that a stated decision replaced, or a feature no source asks for is a page;
  - the reviewer sees the author's reasoning, the product manager sees the conversation, or a part is marked confirmed without the person's explicit yes;
  - an assumption narrows, widens, adds an exception to, or puts a time limit on a rule a source states, or a live feature page has acceptance criteria that shape-work and build-work cannot read.

## Context

- **Who runs it:** a product owner, or someone acting for one, at the start of a release, when they change their mind, or when a product that exists needs its model. It is the first of the 11 commands; `design-ux` and `design-tech` read what it writes.
- **What it reads:** nothing of the work itself. The product manager reads the person's input (from code also the repositories and documents it names), `<product>` when it exists, and what the context holds for its role; the fresh-eyes reviewer reads `<product>` and its sources.
- **What it writes:** the person's input, as given, in its working folder; `<product>`, by the product manager; the issue's run record and status.

## Expectation

- Scenario: S1 — a brief becomes business intents, features with Intent, Context and Expectation, DATA.md and an Actions table, with every rule, number and limit traced to a source line or tagged as an assumption
- Scenario: S2 — an input that cannot name the user, the need and a measure, or that carries --interview, starts interview mode: the product manager hands back one question with its guess, the command asks it on a checked page, whatever human.specify-product says, and wakes the product manager with the answer while its job is unfinished, until a restatement of 5 to 8 lines gets an explicit yes
- Scenario: S3 — an idea that is not yet a need starts refine mode: variations, then two or three directions, then a one-pager the person picks before any page is written, each put to the person the same way
- Scenario: S4 — a stated decision in a change marks each part it replaces superseded, cuts its page to a stub, and leaves no live page stating the old rule
- Scenario: S5 — a confirm with no corrections sets the stage on each page and in the index and settles each open question as proposed, by a script that then runs the check only; no agent starts, and no second review
- Scenario: S6 — no page names a technology, a framework, a vendor, a database or an endpoint
- Scenario: S7 — the person is asked once at the end: every open question of QUESTIONS.md in one brief, each with a proposed answer and what it rests on, or with no proposal when nothing backs one, and the others named
- Scenario: S8 — a feature no source asks for and no stated need requires goes under "Not asked for, may be needed" in the README, never on a page of its own
- Scenario: S9 — the fresh-eyes review gets only `<product>` and the questions, never the author's reasoning, at the effort checks.reviewer-thinking gives; it runs a second round only at the deep depth, or when checks.fresh-review is twice, and a new product manager puts its findings right
- Scenario: S10 — with human.specify-product off, nothing is confirmed: stages stay proposed, and the reply says the stop was skipped
- Scenario: S11 — the run writes down about itself what `evidence` says: at off no run record, no status after each step and nothing checked at the end; at summary one record of at most 150 words and one check; at full a status, a full record and every step proved; the approval (who, when, their words) is kept in `<evidence>/approvals.md` at each; with no issue known, all of it is under _unfiled
- Scenario: S12 — an assumption fills a gap and never changes a rule a source states: a limit, an expiry, an exception or a different way of counting becomes a question to the person, with the rule as written as its default
- Scenario: S13 — a live feature page whose acceptance criteria the shared reader cannot read (a label other than exactly "Acceptance criteria:") fails the check, naming the page and the label it found
- Scenario: S14 — at summary and full, a run that skipped a step, or whose agent was given or opened something it must never see, cannot close as done: the run check closes it as incomplete and names what is missing; it asks for no step a setting turned off, and names each check the person turned off
- Scenario: S15 — every refusal has exactly one message, in its row of the Actions table; a feature page names the row and never words the refusal itself, and one no person sees says why it has no message
- Scenario: S16 — what a person reads stays short, by script: a feature page about 350 words, an assumption one line with its basis, a settled question one line; warned over the limit, refused over 1.25 times it
- Scenario: S17 — one script decides the settings, never prose: where screen-flows is wires or off (light) the feature pages hold the screen notes; the fresh-eyes review runs once at standard, twice at deep and not at light, unless checks.fresh-review says otherwise (risky reads the features that touch sign-in, permissions, secrets, money, deletion, or health or identity records); a value the person set wins, for risky features too, and the run says so
- Scenario: S18 — the person approves one page of at most 600 words that stop_page.py checked, shown exactly as it is: what they approve, what changed, the assumptions that matter most, the open questions and the links
- Scenario: S19 — the product manager and the reviewer each ask the context for what their role must know, no part of the command names a page of the context, and at summary and full the run proves who asked and what came back from which tier and version
- Scenario: S20 — a script, never the command, says on which model and at which effort each agent starts: the product manager on a model for each step of its job (models.product-manager-ask, -design and -fix, opus unless the config names another), the reviewer on models.reviewer, and every agent at the effort its own file names
- Scenario: S21 — the check names every problem at once, and all of them go to one new product manager, once in a run (from code, once in each pass); when the check still fails after that round, the run stops and shows the person what fails
- Scenario: S22 — with --from-code, the product manager first maps what a user or another system can reach (screens, routes, interfaces, events, timed jobs, commands, public functions, pipeline inputs, by the kind of project), followed through the calls and events behind it across every service and repository named; a capability that spans services is one entry citing each, and a call between services is evidence, never a capability; a script checks the map and the person approves its page before any feature page is written; how to find entry points comes from the context, never from the command
- Scenario: S23 — after the map, each approved capability is its own pass: a new product manager writes its pages, its questions are asked once on its own short page that a script checked, and an agent that handed in done is never woken; each later brief carries the person's earlier answers (the map's and each page's) as decisions for the whole model, and a question whose Rests on cites only an earlier answer is refused before its page is shown, naming that answer, and goes back to a new product manager once, then the run stops
- Scenario: S24 — every claim of a page from code cites its sources by kind in the page's Sources, a test, the code or a document with file and line, or the person, and the text names no technology; a source that is not there, or a line past its end, fails the check
- Scenario: S25 — code and a document agree: the page cites both; only the code: the capability's question asks "feature or accident?"; only a document, or built and dropped (shown by code, a test or history): no page, but a recommendation on the capability's page citing the document and that evidence, which the person approves (then a feature, stage proposed, marked recommended) or rejects (kept as one line with its date and why, never recommended again), and a plain yes leaves undecided; they disagree: a question with today's code as its proposed answer; code that looks wrong: written as it behaves and listed as a suspected defect, never fixed in the model; unclear: left out and asked, never guessed
- Scenario: S26 — from code, the fresh-eyes reviewer also gets the cited lines, read only, and checks that each claim says what its line says; still never the author's reasoning
- Scenario: S27 — each page from code records, for each repository it cites, the commit it was checked against, and a script names every page whose cited lines changed since that commit
- Scenario: S28 — each acceptance criterion from code notes "proven by" a test source or "not proven by a test", and the map counts the tests of each capability; a note only: no check fails, no stop waits and nothing is owed for a missing test
- Scenario: S29 — the model is written in its product's own folder, `.garura/product/product/<name>/`: the product named (the first word, or --product for a new one), else the one kept for the issue, else the repository's only one; with no product yet the person is asked for its name, the repository's folder name by default; with several and none named, the run stops and names them
- Scenario: S30 — a capability's page says first what the capability does today, in words that still hold later (its name, who it is for, its own summary and how it is reached), never leading with counts of pages, features or cited lines; a count stays lower down as a plain note, and the map's page likewise; the page the person approves never names a business intent (no "Serves" line), while the intents stay in the model
- Scenario: S31 — the search of the whole commit history for features built and dropped runs only at the deep depth, by the product manager's brief; at light and standard only the code as it is now and its own notes are read

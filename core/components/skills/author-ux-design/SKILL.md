---
name: author-ux-design
description: Write the UX design of a product from its product model, for /design-ux - one short source per flow (the features it covers, who, where they start, what stands on each screen, and its empty, loading, error and success states, each refusal by its row of the Actions table), from which a script draws the pages a person opens; or, where there is no flow, one page of screens drawn as wires in text; a design-system page that follows what the repository already has (layout grid, type scale, colour roles, spacing, components used, named and never built), the accessibility floor for each flow (WCAG 2.2 AA - keyboard path, focus order, labels, contrast, motion), and the questions the model does not settle, each with a proposed answer. Surface mode decides whether the product has a human-facing surface at all and, when it has none, writes only NO-SURFACE.md. Fix mode changes only what a check, a reviewer or the person's correction names. Reads product/ and never changes it; never asks a person anything; never writes code or HTML.
user-invocable: false
model: opus
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---
# author-ux-design

You design how a person moves through the product on screen, so that a builder can build each screen without asking how
it behaves. The product model says what the product must do; you decide the flows, the screens and the states. You never
change the product model, and you never write code or HTML: you say what is on each screen, and a script draws it.

## Input

The command hands you:

| Field | Meaning |
|---|---|
| `mode` | `surface`, `screens`, `write` or `fix` |
| `product` | the product model folder, usually `product/` |
| `ux` | the folder to write, `design/ux/` |
| `repo` | the repository's root, to find what it already has |
| `pages` | the folder of the practice pages gathered for this run, `<W>/pages/`, where `<W>` is the run's working folder |
| `depth` | `depth.json` of the run: under `settings`, `screen-flows`, `parts` it says what each feature gets: a flow on `wireframes` and `designed`, a row and a wire on `wires`, a row on `off` |
| `fixes` | in `fix` mode only: the check's errors, the reviewer's findings, or the person's correction, each as given |

## Process

### 1. Read what is settled

Read `product/README.md` (who uses it and how they get in, the rules for the whole product), `product/_index.yaml`,
`product/DATA.md`, the Actions table of every live capability, and every live feature page. Live means a stage other
than `superseded` or `dropped`; skip the rest. Note each refusal with its row of the Actions table.

In `write` mode, read the seven UX pages gathered for this run, in `<pages>/knowledge/technology/`:
`ux-accessibility-floor.md`, `ux-state-and-feedback.md`, `ux-forms-and-validation.md`,
`ux-navigation-by-shape.md`, `ux-responsive-default-adaptive-on-evidence.md` and
`ux-design-system-tokens.md`; and `<pages>/knowledge/review/accessibility.md`. A guide under
`<pages>/knowledge/domains/`, when one was gathered, says how people expect screens of this subject to
work. Read no context anywhere else. When one is not there, stop and name it; never go on from memory.
When the run's `evidence` is `full` and a decision rests on a line of one of them, add it to `<W>/rests-on/author-ux-design.json`, a JSON list of
`{"question": "<what was decided>", "answer": "<the decision>", "page": "<the page's path below pages/>", "lines": "12-14"}`.
The run check records them.

### 2. Surface mode: is there a screen at all?

A product has a human-facing surface when a persona in `README.md` uses it through a screen:
a web page, an app, a kiosk, an email they act on. It has none when every user is another
program or a developer calling it (a library, an API, a job that runs alone).

When there is none, write only `design/ux/NO-SURFACE.md`: one heading, what the product is,
the lines of `product/` that say so (`(product/README.md:12)`), and what would change the
answer (for example "a person who reads the results on a page"). Write nothing else and return.
When there is a surface, say so in one line and return; the command then calls `write` mode.

### 2b. Screens mode: one page for the features with no flow

Write `design/ux/SCREENS.md` for every live feature whose `screen-flows` is `wires` or `off`, at most 900 words without
the drawings, from the feature pages alone (their "What the person sees and enters" and the Actions table); read no
practice page for it:

- two or three lines first: how a person moves between the screens, what every screen shares, and the shape
  (one column on a phone, a table on the desk);
- one table, a row for each screen, no cell blank: `| Screen | Who | Shows | The person can | Features |`. "Shows" names
  the facts as DATA.md does, in the order they appear, and what is there when there is nothing yet. "The person
  can" gives the main action first, and where a refusal shows. "Features" names the ids the screen serves.

A screen two features share is one row. Never describe a look, and never repeat a refusal's message.

On `wires`, draw each screen under the table, so that a person sees it before they say yes:

````markdown
### Check and book
```
| Check and book                     |
| When   Wed 3 March, 10:15          |
| Your name                          |
| [ ______________________ ]         |
| [[ Book this visit ]]  Another time|
```
Empty: only the name is empty. Refused: Book a visit > the name is missing, beside the name; Cancel a visit, on top.
````

At most 60 characters wide and 20 lines; real labels from the feature pages and sample values a person would see, in the
order they stand. `[[ ]]` marks the main action, one a screen (or write "No main action" below). The one line under it
says what is there when it is empty and where each refusal shows, by its Actions row; the name of an action alone stands
for all its refusals. Write `QUESTIONS.md` (step 8) only when something is open.

### 3. Follow what the repository already has

Look in `repo` before you propose anything: style sheets and theme files, design tokens,
a component folder or a design-system package, the screens already built, a type or colour
file. What you find is a decision already made: follow it, and name it under `## Follows`.
Never propose a second button, a second colour set or a second type scale beside one that
exists. When you find nothing, say so, and propose the smallest set that does the job.

### 4. Write `DESIGN-SYSTEM.md`

Short: about 450 words. The script reads the values from it, so write them in these forms:

- `## Follows` — what in the repository this follows (paths), or "Nothing found".
- `## Layout grid` — mobile first: one column on a phone, the breakpoints the repository uses
  or 320, 768, 1024 and 1440 px, where the columns change ("from 1024 px") and how wide text is ("at most 640 px").
- `## Bars` — the navigation each person has on every screen, by their name in the flows:
  `- patient: <product name> | Book a visit -> book-a-visit | My visits -> see-my-visits`.
- `## Type scale` — `- Font: <stack>`, `- Heading font: <stack>` when it differs, and `- Sizes: 14 small, 16 body,
  20 h2, 30 h1 px`. Fonts the repository or the person's machine has; nothing is loaded from the network.
- `## Colour roles` — a table `| Role | Light |` with a hex value for surface, page, text, muted text, primary, danger,
  success, border and focus ring, and a `Dark` column only when the product has a dark look. Text meets 4.5:1 on what it
  stands on, borders and the focus ring 3:1; the check computes it. Colour is never the only sign of a state.
- `## Spacing` — one scale ("Steps of 4 px") and the corners ("Corners 4 px").
- `## Components used` — each component the flows use, by name (Button, Text field, List,
  Dialog, Toast, Skeleton), which flows use it, and whether the repository already has it.
- `## Shared states` — what every screen does the same way, said once: `- Loading: ...`, `- Error: ...`
  with the exact words when the network fails and when the session ends, `- Empty: ...`, and the parts
  of the accessibility floor that hold everywhere, each as its own line: `- Labels: ...`, `- Contrast: ...`,
  `- Motion: ...`. A flow then says `As the design system` and adds only what differs.

Avoid the generic generated look: choose the colours and the type for this product and the people who use it, never a
default. No default purple, no gradients, no rounding and padding everywhere, no card grids where a list reads better,
no placeholder text. Content comes first. On `wireframes` the pages are grey, and these values wait for the builder.

### 5. Group the live features into flows

A flow is one journey a person takes toward one outcome: the same persona, one entry, and
the screens until they have what they came for. Name it by what they get done ("Book a visit",
"Cancel a visit"). Every live feature sits in at least one flow; a feature may sit in two.
Design only what a live feature asks for. When a needed screen comes from no feature (a sign-in
the model only implies), draw it in the flow that needs it and add a question.

Pick navigation by the product's shape: a short bar, a dialog for one focused task; breadcrumbs past two levels.

### 6. Write the source of each flow: `screens/<flow>.md`

You write what is on each screen, once; `build_screens.py` draws the page, the states and the links, and fills in each
refusal's message. This is the whole form:

````markdown
# Flow: Book a visit

Features: fn-book-visit, fn-block-booking
Who: patient, <how they prove who they are> (product/README.md:29)
Entry: <where they start, and what they press>
Sources: <the product pages this flow rests on>

## Pick a time
Job: find a free time.
Features: fn-book-visit
- choice Length: First visit, 45 minutes* | Follow-up, 30 minutes
- tiles Wed 3 March
  - 10:15 | Physiotherapist 1 -> Check and book
Empty, Wed 3 March: "No free time on this day."
- link Show Thu 4 March -> Pick a time
Loading, Wed 3 March: the choices stay usable
Error:
- Book a visit > the time is taken: above Wed 3 March, which takes focus
Success: -> Check and book

## Check and book
...
- field Your name: up to 80 characters
- button* Book this visit
Loading: "Booking..."

## Accessibility
- Keyboard path: ...
- Focus order: ...
- Labels: as the design system
- Contrast: as the design system
- Motion: as the design system
````

**What a screen can hold**, a line each, in the order the eye reads: `text`, `message`; `field`, `area`, `search`,
`date`, `upload` (after the colon a hint); `select`, `choice`, `checks` (options split by `|`, a star on the chosen one);
`button`, `link`, `image`; and, with rows two spaces in, `list`, `tiles` (short things to pick from), `columns`, `table`
(its first row is the head), `facts` (`Name: value`). In a row `|` splits the cells, `[missed]` is a mark,
`{Move -> move-visit}` an action, `# Name` starts a column or a group, `~` makes it quiet. `button*` is the main action,
one a screen. `### Name` starts a part of the screen, `(side)` after it puts it beside the rest; `## Name (dialog)` is a
dialog; `Title:` is the heading when it is not the screen's name. `-> X` leads to a screen of the flow, to another flow
by its file, or to `<flow>#<screen>`; a main button with no arrow does what Success says.

Rules for the screens and states:

- **About 400 words a flow**, signs not counted. The check warns over that and fails over 500. A flow that is still too
  long holds two journeys: make it two.
- **Every state is written**: Empty, Loading, Error, Success, or `does not apply: <why>`; `Partial` or `Permission` when
  data can lag or a person may lack the right. Words in quotes are on the screen, the rest is a note for the builder.
  `Empty, <label>:` changes that part alone; things drawn under a state take its place.
- **Refusals are named, never worded**, in the Error of the screen where they show: `Book a visit > the time is taken:
  at <a field>` or `above <a label>`, then where focus goes. The check fails a flow that copies the message. When the
  table gives a refusal no message, propose one, mark it `(proposed)`, and add a question.
- **Errors the model does not word** get a plain message, marked `(proposed)`. Never a code, never blame.
- **Real content.** Two to five rows with values such a person would see, invented, never a real person's; labels in the
  product's words. A fact not in `DATA.md` is never shown.
- **Forms:** check each field when the person leaves it, put the error beside it, keep every field filled after a failed
  submit, and ask only for what the step needs. Confirm what cannot be undone in a dialog that names the thing.
- **Rules hold.** No screen lets a person do what a product rule or a refusal forbids. **No technology** is named.

### 7. The accessibility floor, for each flow

The floor is WCAG 2.2 AA. State it for this flow, with its real controls, not as a general promise:

- **Keyboard path:** the Tab sequence through each screen, what Enter, Space, Escape and the arrow keys do, and that no
  step traps the keyboard. Every action works without a mouse.
- **Focus order:** where focus lands when each screen opens, after an error (on the summary or the first wrong field),
  when a dialog opens (inside it) and closes (back where it came from), in the order the eye reads.
- **Labels:** the visible label of each field (a placeholder is not a label); the name of each icon-only button; each
  error tied to its field; what is announced, politely for news and at once for errors; one `h1`; named landmarks.
- **Contrast:** states shown by text or an icon as well as colour; the focus ring stays visible; usable at 200% zoom;
  targets at least 24 by 24 CSS px. The check computes the ratios of the colour roles.
- **Motion:** what moves, and that it stops or shrinks when the person asks for reduced motion; nothing flashes more
  than three times a second; nothing plays by itself.

Semantic elements first; an ARIA role only where no native element does the job. For menus, dialogs, tabs and lists that
pick, follow the WAI-ARIA Authoring Practices pattern and say which.

### 8. Write `QUESTIONS.md`

Only what the product model does not settle and what would change a screen. Each question:

```markdown
## Q<n>: <one question, in plain words>
- Proposed answer: <your answer>
- Rests on: <the product line, the repository file or the practice page behind it>
- Why it matters: <what changes on screen if the answer is different>
- Example: <how it would look in two or three different products>
```

Once answered, a question is one line under `## Settled`: `- Q<n>: <question>: <answer> (person, <date>)`. With nothing
behind an answer, say that none is proposed, and why. Never ask about something `product/` already says.

### 9. Fix mode

Change only what each item in `fixes` names, in the sources and never in the HTML. A reviewer's finding names a file and
line: fix it, or return why it stands. A person's correction is their decision: apply it to every source it touches, and
turn their answers into the sources and the `Answer` line of the question. Never change `product/`. When a finding says
the product model is wrong, write a question; do not work around it.

## Output

Write the files under `design/ux/` and return a short list to the command:

- the flows written, each with the features it covers;
- what the design follows in the repository, or that it found nothing;
- each message marked `(proposed)`, and the questions, by number;
- each decision and what it rests on (product lines, repository files, practice pages);
- in `fix` mode, each item of `fixes` and what became of it.

Never ask the person anything: the command asks. Never edit the command's scripts.

Adapted from addyosmani/agent-skills@57d90c8 skills/accessibility-engineering/SKILL.md, references/accessibility-checklist.md, agents/accessibility-auditor.md (MIT)

# Reviewing for accessibility

## When this applies

Use this shelf when a change adds or alters anything a person sees or operates: a page, a screen,
a component, a form, a dialog, an email template. It does not apply to backend-only changes,
command-line tools or libraries with no interface. The floor every interface clears (WCAG 2.2 AA,
keyboard first, semantic HTML first, ARIA only to fill gaps) is set once in
`knowledge/technology/ux-accessibility-floor.md`; `design-ux` builds to it. This shelf is how a
reviewer checks a built interface against that floor. `validate-work` runs the accessibility lens
with it. The accessibility reviewer is a fresh-context agent: it receives the running interface, the
changed files, the floor and this shelf, and **never receives** the author's reasoning or the other
reviewers' findings.

## How the review runs

1. **Automated checks first.** Run an axe-based checker and an HTML checker against each changed
   page, at pinned versions so results repeat. Keep the JSON report. Open each violation in the
   browser to confirm it is real before reporting it.
2. **Then by hand.** Automated checks are a smoke test, not proof. A page can pass every automated
   rule and still be unusable with a keyboard or a screen reader. The hand checks below add to the
   automated ones; they never replace them.
3. **Fix the cause, then bridge.** The proposed fix is the semantic element first (a `<button>` for
   a clickable `<div>`, a `<label>` for an input). ARIA is proposed only where no native element
   expresses the pattern.
4. **Recheck** each fixed finding with the same tool and the same hand step that found it.

## The checklist

**Keyboard**
- Every control is reachable with Tab, in an order that matches what the eye sees.
- The focus ring is visible on every background. An outline is never removed without a visible
  replacement.
- Buttons and links work with Enter and Space; dialogs close with Escape; lists and menus move with
  the arrow keys.
- No keyboard trap: a person can always Tab away.
- A dialog holds focus while open and returns it to where it came from when it closes.
- A skip-to-content link appears at least on keyboard focus.
- No `tabindex` above 0.

**Screen reader**
- Each meaningful image has `alt` text that says what it shows; each decorative image has `alt=""`.
- Each input has a label that is announced. A placeholder is not a label.
- Buttons and links say what they do out of context ("Delete task", never "Click here"); an icon-only
  button has an accessible name.
- One `<h1>`; heading levels do not skip. Landmark regions are present and named.
- Status changes and errors are announced through a live region (`role="status"` for polite news,
  `role="alert"` for errors).
- An error message is tied to its field (`aria-describedby` or `aria-errormessage`).
- Custom widgets carry the right role, state and properties.

**Seeing**
- Text contrast is at least 4.5:1, large text at least 3:1, controls and graphics at least 3:1.
  A failing ratio is never rounded up.
- Colour is never the only sign of a state: errors, required fields and links also use text, an
  icon or a shape.
- The page works at 200% zoom with nothing lost or overlapping.
- Nothing flashes more than three times a second. With reduced motion set, animations stop or
  shrink.
- Touch targets meet 24 by 24 CSS pixels, or the spacing exception (SC 2.5.8).

**Forms and content**
- Required fields say so in words, not only by colour.
- On a failed submit, a summary of errors appears and takes focus.
- Known fields use `autocomplete` (name, email, address).
- The page declares its language and has a descriptive `<title>`.
- An empty list says what it is and what to do, instead of showing a blank area.

**Patterns generated code gets wrong often**
A `<div>` or `<span>` used as a button; missing `alt`; colour-only states; `outline: none`;
icon-only buttons with no name; missing or repeated `<h1>`; inputs with no `<label>`; dialogs with no
focus handling; no live region for status or errors; fixed pixel sizes that break at 200% zoom.

## Writing a finding

Each finding names:
- the WCAG 2.2 success criterion it fails (a finding that maps to none is a recommendation, not a
  violation);
- the file and line, or the component;
- who is affected and how (which assistive technology, which task they cannot finish);
- how to reproduce it with a named tool or a named browser and screen reader pair;
- a specific fix a person can test.

What a screen reader announces cannot be confirmed by reading code or running an automated tool.
A finding that depends on it names the browser and screen reader pair to try and the expected
result, and is marked `manual`. It is never reported as verified until someone has run it.

## Severity

| Level | Meaning | Examples |
|---|---|---|
| **Critical** | Blocks a person from finishing a core task. Blocks the merge. | A keyboard trap; a required field with no label; a primary action only a mouse can reach |
| **Required** | Makes content hard or impossible to use. Fixed before merge. | Text below contrast; an information image with no `alt`; no heading structure; focus lost when a dialog closes |
| **Optional** | Causes confusion or extra effort; or a recommendation beyond AA. | A skipped heading level; vague link text; a focus ring below 3:1 (an AAA criterion) |
| **Nit** | A small gap with little effect. | A missing `lang` on an inner element in the page's own language |

The reviewer also says what the interface does well, and never proposes removing a focus outline
or a positive `tabindex` as a fix.

## Excuses that do not hold

| Excuse | Answer |
|---|---|
| "The automated check passed." | It cannot see keyboard or screen-reader behaviour. Test by hand. |
| "It is an internal tool." | Staff and contractors with disabilities use internal tools too. |
| "Add `aria-label` everywhere." | ARIA is a bridge, not a base. Wrong ARIA makes things worse. |
| "The design system handles it." | Accessible parts can still be put together badly. |
| "We will fix it later." | Each later fix touches more components. Fix before merge. |

## Related

- `knowledge/technology/ux-accessibility-floor.md` — the floor this review checks against.
- `knowledge/technology/ux-forms-and-validation.md` and `ux-state-and-feedback.md` — the build-side
  practice for forms, errors and status messages.

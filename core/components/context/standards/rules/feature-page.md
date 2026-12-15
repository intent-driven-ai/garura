# Feature Page

What a good feature page looks like in the product model (ADR 075). A feature is one thing a
person does inside a capability, and its page holds its own Intent, Context and Expectation. There
is no separate ICE page for a product part. `specify-product` writes the page and its check script
tests the shape; a person, a reviewer or `design-tech` reads a page against this rule.

This rule replaces the old ICE rubric, which described ICE as a page of its own.

## When this applies

Whoever writes or changes a feature page of the product model, and whoever reads one against this rule.

## The parts, in order

| Part | What it holds | Rule |
|------|---------------|------|
| Title | `# Feature: <verb phrase>` | One thing a person does. A title that needs "and" is two features. |
| Header line | `Serves: bi-<n>` and `Stage: <stage>` | Names every business intent it serves. Stage is proposed, confirmed, superseded or dropped. |
| **Intent** | One sentence | What the feature achieves for the person, and the limit it keeps. Exactly one goal. |
| **Context** | Who, Depends on, Read first, Out of scope | Who acts and how they prove who they are, in plain words. Assumption tags once, on the Depends on line. |
| **Expectation** | What the person sees and enters, when it is refused, what the product keeps, what it sends, rules, acceptance criteria, an example | Settles every product decision a builder would otherwise ask about. |
| Sources | Source file and lines | Every page names the source lines it came from. |

## The Expectation, in detail

- **Allowed input:** kinds, sizes, limits and how many, each traced to a source line or tagged as
  an assumption.
- **Refusals:** each refusal, named by its row of the capability's Actions table, `Book a visit > the
  time is taken`. The message the person sees is written once, in that row, and never on the page.
- **What the product keeps:** the facts it records, named the way `DATA.md` names them.
- **What it sends:** each message, to whom, and its wording when the wording matters.
- **Acceptance criteria:** at most five Given / When / Then lines for what must work, and at least
  two "Must never" lines for what must not happen. Each one is testable by someone who did not
  build it. These lines are what a hidden eval covers (`eval-format.md`).
- **Example:** one concrete case, with personas, times and results.

## Length

A feature page is about 350 words. The check warns over that and fails over 437. What makes a page
long is said elsewhere: the message of a refusal (the Actions table), a rule of the whole capability
(its page), a rule of the whole product (the README), what another feature does (its own page). When
it is still too long, it holds two things a person does. No fact a builder or a check needs is dropped
to make it shorter.

An assumption is one line with its basis, at most 35 words. A question that is settled is one line:
the question, the answer, the date and the assumption it became.

## Numbering and ids

Acceptance criteria and "Must never" lines are numbered by their order on the page, from 1, each
kind on its own count. Their ids are `<feature-id>/criterion-<n>` and `<feature-id>/never-<n>`,
with the feature id as in `<product>/_index.yaml`, for example `fn-book-for-caller/criterion-2`.
Every command reads a page this way: an eval scenario carries `@criterion-<n>` or `@never-<n>`
under the feature's file (`eval-format.md`); a test carries `<feature-id> criterion-<n>` in its
docstring, or `test_<feature_id_with_underscores>__criterion_<n>` (`__never_<n>`) in its name; a
defect test with no criterion carries `defect`. Inserting or reordering lines moves the ids.

## Trace or label

Every rule, number and limit cites the source line that says it, `(brief.md:15)`, or carries an
assumption tag, `(A7)`. A citation must point to a line that really says it; when the line only
suggests it, use an assumption tag instead.

## What goes wrong

- **Two goals in one Intent.** "A patient can book and pay" is two features unless paying is part
  of booking.
- **Technology on the page.** A framework, vendor, database, endpoint or screen component belongs
  in `design-tech`'s output, never on a feature page.
- **"Done means: all acceptance criteria pass."** It adds nothing; leave it out.
- **A refusal worded on the page.** Then the same refusal has two messages the day one of them
  changes. Name the Actions row.
- **A rule for the whole product copied onto the page.** It is written once, in the model's README.
- **A feature nobody asked for.** It goes in the README under "Not asked for, may be needed".
- **An old rule left standing.** When a stated decision replaces a feature, the page shrinks to a
  stub of at most five lines naming what replaced it and why, and every page that still states the
  old rule is rewritten.

## Examples

**Clinic** — Intent: a patient cancels a booked visit up to 24 hours before it, and the slot opens
for others. Must never: a cancelled slot stays blocked; a patient cancels someone else's visit.

**Shop** — Intent: a shopper with no account checks out a cart by card. Must never: a card number is
stored; an order is taken with no payment.

**Accounting firm** — Intent: a client uploads a year's receipts for their tax return, as files of
at most 10 MB each. Must never: a file is lost with no error; another client can open the files.

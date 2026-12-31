# For each learning, /learn-work shows the learning, why it is that kind, and why the project should learn it

The person who approves the lessons of `/learn-work` cannot understand them. For each learning they want to read three things before they say yes.

**Seen on 2026-12-28, with #1198.** The page would have shown this:

> When a sub-agent changes files after a yes, compare them with a list made before it started, as `what_changed` does, because a feature nobody had approved was confirmed.

The product owner: "l1 and l2 are not understandable. this is very bad writing".

## What the person reads for each learning

The product owner, 2026-12-30: "for each learning, what I want to read before I approve is: learning; why is it a practice, standard, arch etc.; your reason why the project should learn it".

1. **The learning.** What the project does from now on, in words anybody understands. It is also the heading.
2. **Why it is this kind.** Whether it is a practice, a standard, an architecture decision or another kind, and why it is that one and not another. The kind decides where it is kept.
3. **Why the project should learn it.** The reason of the one who drafted it: what the next builder here gets wrong without it.

There is no story of what happened beside these three.

An example:

> **Learning:** When a script needs to know whether a review still counts, it calls `is_fresh`. It does not compare the commits itself.
> **Why it is a standard:** every script that lands or checks work has to answer this question the same way. It is no architecture decision, because nothing about how the parts fit together was chosen.
> **Why the project should learn it:** an agent would compare the two commits by itself. It would then ask for a new review although no code had changed.

## What this issue no longer holds

- The part with a story of what happened: dropped by the product owner on 2026-12-30.
- The lines about the product model on the same page: they go with #1271.
- No code in the person's part: replaced by #1271, which shows the code an agent would write beside ours. Settle in the design how that code stands beside these three points.
- Which learnings are worth showing at all: #1271 says that.

## Order

Built after #1271 (`/learn-work` teaches how we write code here, and leaves the product model alone), on its code: both change the same page.

Serves: garura fn-draft-lessons-as-rules fn-approve-lessons-on-one-page


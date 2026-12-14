# Doubt review: a fresh reviewer tries to disprove a claim

## When this applies

Read this when a command is about to let a non-trivial decision stand: a design choice in
`design-tech`, a spec page in `specify-product`, a commit in `build-work` or `fix-work`, or a
claim such as "this is safe", "this scales" or "this matches the feature page". A long session
turns guesses into "facts" without anyone noticing; a doubt review hands the work to a reviewer
in a fresh context whose job is to find what is wrong. It is Garura's fresh-eyes reviewer
(command standard, rule 3): an agent with a **Never receives** list that keeps the author's
reasoning and claim away from it. A doubt review runs while the work can still change cheaply;
`review-work` is the verdict on the finished change. Use both. In `build-work` and `fix-work` the doubt is
about the approach to risky work, before any code; there the stop for a person comes right after, so it runs
once or twice, each time with a new reviewer (`checks.doubt-check`).

## What counts as non-trivial

A decision counts as non-trivial when any one of these is true:

- it adds branching logic or changes it;
- it reaches across the boundary of a module or a service;
- it claims a property no compiler checks (thread safety, idempotency, ordering, an invariant);
- it is right only because of context a later reader cannot see;
- it cannot be undone easily (a data migration, a public interface change, a release).

Skip it for renames, formatting, file moves, reading code, running tests, a one-line change whose
correctness is plain, a clear instruction from a person, and a person who asked for speed.
Doubting every keystroke ships nothing.

## The cycle

1. **Claim.** Write the decision in two or three lines, and why it matters if it is wrong.
   If you cannot write it that short, you have a feeling, not a decision.

   ```
   CLAIM: The retry on payment capture never charges a card twice.
   WHY IT MATTERS: a double charge reaches a customer and is hard to undo.
   ```

2. **Extract the artifact and its contract, with your reasoning stripped.** The reviewer gets
   the smallest unit it can hold in one read:
   - code: the diff, or the one function, and never the whole file;
   - a decision: the proposal in three to five sentences, and the limits it must meet;
   - an assertion: the statement and the evidence offered for it.

   The **contract** is what the artifact must meet: the feature page's Expectation and "Must
   never" lines, the interface contract, the quality floor. Strip your reasoning, not the
   evidence: if a caller, guard or test bears on the claim, include it. If the unit is too large
   for one read, split it first.

3. **Doubt it in a fresh context.** Start the reviewer agent with the artifact and the contract
   only. Its **Never receives** list names the claim, the author's reasoning, the conversation
   and earlier findings. Handing over the claim buys agreement. The prompt is adversarial:

   ```
   Find the faults in this artifact. Treat the author as overconfident. Hunt for assumptions nobody wrote down, unhandled edges, hidden shared state, ways the
   contract can be broken, conventions it breaks, and failure under odd input.
   Do not validate and do not summarise. List the issues, or say plainly that
   you found none after a full read.
   ARTIFACT: ...
   CONTRACT: ...
   ```

   This prompt overrides a reviewer persona's habit of balanced praise. An agent cannot start
   another agent: only the command starts the doubt reviewer.

4. **Reconcile.** The findings are data, not a verdict; the command still decides. Re-read the
   artifact against each finding and put it in the first class that fits:

   | Class | What you do |
   |-------|-------------|
   | Contract misread: the reviewer was misled by an unclear contract | Fix the contract, and classify again next cycle |
   | Valid and actionable | Change the artifact, and run another cycle |
   | Valid trade-off | Keep the artifact; write the trade-off down where the person sees it |
   | Noise: right only with context the reviewer lacked | Note it, and ask whether the contract should have carried that context |

5. **Stop.** Stop when a cycle brings only trivial or already-weighed findings, after **three
   cycles**, or when a person says to go on. Never run a fourth cycle alone: three cycles with
   real findings left is news about the artifact, and the person hears it. If three is plainly
   too few, the artifact is too big; split it and start again. Do not raise the limit.

A failing test written before the code (`standards/rules/test-first.md`) is a doubt review made concrete for a
claim about behaviour: it tries to disprove the code before the code exists.

## What the reviewer does

You are the fresh reader. You were not told why the work is as it is, and you do not guess.

- Read the contract first, every rule and every source line. Then read the work from its start to its end.
- Treat the author as overconfident. Hunt for what nobody wrote down: an assumption stated as a fact, an
  edge with no answer, two parts that cannot both be true, a rule of the contract the work leaves out, and
  something in the work that no line of the contract asks for.
- Open every citation. A line that only sounds like the claim does not back it.
- Say each fault as the file and line, what is wrong, and the line of the contract it breaks. A fault you
  cannot tie to the contract, or to what a reader would do wrong because of it, is taste: leave it out.
- Do not praise, do not sum up and do not rewrite. When a full read finds nothing, say so in one sentence.

## A review for show

A review for show is going through the motions while validating. Its checkable sign: over two or
more cycles in which the reviewer raised substantive findings, none was classed actionable. Stop
and tell the person. Other signs:

- the reviewer's prompt asked "is this good?" instead of "find what is wrong";
- the claim or the reasoning reached the reviewer;
- the contract was left out;
- the reviewer ran again on an unchanged artifact;
- findings were accepted, or dismissed, without re-reading the artifact text;
- the doubt ran only after the commit.

## Record

The command's run record lists each cycle: the claim, what the reviewer received (by name, never
the claim), each finding with its class, and why the loop stopped.

## Done when

- Every non-trivial decision was written as a claim before it stood.
- Each non-trivial artifact had at least one fresh-context review, or a failing test for a
  behaviour claim.
- The reviewer got the artifact and the contract, never the claim or the reasoning.
- Every finding was classed against the artifact text.
- A stop condition was met and recorded.

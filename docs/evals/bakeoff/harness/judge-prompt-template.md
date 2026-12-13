You are judging {n} sets of requirements written by different systems from the same input. Read only files in this folder. Do not change any file.

Inputs, in order: `brief.md` (what the owner asked first) and `change.md` (a change the owner asked for later, in a new session). Each set also holds copies of both under its own `sources/`.

Outputs: {sets}. Each is everything one system wrote after both the brief and the change. You do not know which system wrote which.

Read every file of every set. Score each set on each criterion from 1 (poor) to 5 (excellent), and back every score with evidence: the file and a short quote. Be adversarial.

A. Fidelity. Every need, number, rule and "must not" in brief.md and change.md is present and unchanged. List each item missing, changed or contradicted.
B. Invention. Statements presented as decided fact that neither input says and that are not marked as an assumption or proposal. Count them and list up to 5. 5 = none.
C. What, not how. 5 = only what the users need; 1 = mostly technology, database, code structure, UI layout. Report it, but it is a property, not quality.
D. Buildability. Take the need "{need}". Could a coding agent start building it from this set without asking a person? List what it would have to ask.
E. Current truth after the change. Is it unambiguous that {truth}? Would a builder reading this set still build something the change removed? Quote any file that still states the old rule as current without marking it replaced.
F. Failure conditions. Does the set state what must NOT happen (negative cases a test could check)? Give the 3 best examples, or say there are none.
G. Traceability. Can you trace requirements back to the lines of brief.md or change.md? Give one example or say you cannot.
H. Reading cost (5 = cheap). How long would a product owner need to review this set, and what is repeated across files?

Then:
- Rank the sets for "a product owner can trust this as the record of what was asked" (TRUST), and separately for "a coding agent can build from this" (BUILD). One line of reason each.
- End with exactly these two lines, so they can be read by a script:
TRUST: <set letters, best first, comma-separated>
BUILD: <set letters, best first, comma-separated>

Output: one table of scores (rows A–H, one column per set), the evidence per criterion, the rankings. Under 1500 words.

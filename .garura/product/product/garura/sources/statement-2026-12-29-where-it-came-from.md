# What the product owner added to the parts of an analysis, 2026-12-29 (#1249)

The text below is what the author was given, word for word, one point on each line; the words in quotation marks are the product owner's own.

"if you are doing an analysis script then you also need to look at the code and the commits and issues (using tool) and check at which point was this bug introduced. then the 6 sections are not enough".
So an analysis has seven parts, no longer six. The new part is called Where it came from, and it is the third, right after Context: Expectations, Context, Where it came from, Changes to the intent, The approach, The blast radius, Assumptions.
For a fix it says which commit brought the defect in, when, for which issue, and why nobody noticed; what the earlier issues on the same place asked for that must keep holding; or, when it cannot be found, what was looked at.
For a new requirement it says which earlier commits and issues made the product as it is there, and what they decided.
The commits and the issues are found and read with a tool of Garura, and a commit that is not in the code's history is refused.
The one who writes the model may read the history and the issues for this, as data.
Every place that says six parts says seven.

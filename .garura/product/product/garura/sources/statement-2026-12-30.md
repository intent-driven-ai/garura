# The product owner's answers on /fix-work and the open questions, 2026-12-30 (#1249)

Their words:
1. "fix work needs to be really quick, right? It's a defect, so you have to understand when the parts are needed." "Ideally, you should be able to look at the defect, the code, and the issues on GitHub, and just do this piece out. You shouldn't be going all the way to intent, action assumptions, ADRs, and whatnot, unless and until absolutely needed. If you're doing this under a specified product, then you have to touch the product model per se."
2. "if you're running a fix work and you have analysis, you have to show the analysis to a human. You can't proceed by skipping it. Yeah, if the analysis was wrong and you're going to do re-analysis, same logic: you have to ask the user."
3. "Ignore the different computer story."
4. "Yeah, the light settings stay. You're not overriding the light settings."
5. "If a human is overriding, you record the evidence: who approved and why."
6. They said "yes, build these three now" to: /fix-work gets short; nobody can skip the analysis of a fix, the off switch goes; these answers go into the product model, with the rule that the agent writing the model may read git and the issues.

[What this decides, in the session's words.]
- A fix works from the defect, the code, git and the issues. Its analysis has: what is wrong and why; where it came from; what will change; the new tests, and each existing test that is rewritten; and what the analyst assumed. Any other part stands in it only when that fix needs it, and the page leaves out what is not there. The product model is opened only when the report does not show what the right result is, or whether it was ever promised. A fix names a feature only then.
- A new requirement in /specify-product keeps all seven parts.
- Every fix waits for the person's yes. No setting turns that off. A new analysis is shown and asked again. (Q52 for /fix-work, Q59, Q61)
- Q58: at light one builder still writes both the test and the fix.
- Q60: a lowered quality bar that is put back is shown to the person first, on a short page, and waits for their yes like every fix. It needs no analysis.
- Q63: a yes holds in a later run on the same computer, while the analysis is the same. Nothing is done for another computer.
- Q65: a defect that ends with nothing to fix asks its question and has no analysis to approve.
- Q62 (the last page of a model written from code) was explained to them and proposed as: what the yes confirms, what changed, the open questions and the links. They raised nothing against it, and said that their questions are answered.
- These behaviours are built.

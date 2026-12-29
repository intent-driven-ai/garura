# The product owner's decision on Garura's business intents, 2026-12-28

The product owner's words: "these are too many.... we should have 1 for each command". "1 capability sits under an intent." "the capability pages cant change... but we have to sort intents. and intents need better titles too."

On the 14 intents below, with the additions to 11, 12, 13 and 14 that were proposed to them: "its okay. record it. f they dont deliver yt in garura, we can add that later."

The 14 intents replace all 37. For each: its title, its Outcome, the capabilities under it, and the old intents it replaces.

1. Agree what the product must do. Outcome: A specifier is able to describe their idea of what the product must do. Capabilities: cap-specify-product. Replaces bi-1, bi-2, bi-3.
2. See the screens before they are built. Outcome: A designer is able to review and design the surface that is going to be used by the consumers. A surface could be a web channel, an agent interface, or an API. Capabilities: cap-design-ux. Replaces bi-4, bi-5.
3. Decide how the product will be built. Outcome: A designer is able to describe via context how the product should be built through its technical design, quality bar, and creating architectural decision records. Capabilities: cap-design-tech. Replaces bi-6, bi-7, bi-8.
4. Break the work into small tasks. Outcome: A builder is able to break the work into smaller tasks that allow the agents to execute their work with high confidence. Capabilities: cap-shape-work. Replaces bi-9.
5. Build what was asked, and prove it with tests. Outcome: A builder is able to create tests using the expectations defined as part of the product to prove that what is built actually is delivered. Capabilities: cap-build-work. Replaces bi-11, bi-12, bi-13.
6. Fix a defect at its cause. Outcome: A builder or a designer is able to fix the defect quickly without having any dependencies on a product model being fully available. Capabilities: cap-fix-work. Replaces bi-14, bi-15.
7. Have work reviewed by someone who did not write it. Outcome: A builder is able to review the work by a new subagent, especially one who did not write the code. Why: this is to avoid reward hacking. Capabilities: cap-review-work. Replaces bi-16, bi-17.
8. Land finished work safely. Outcome: A builder is able to land or ship the finished work safely using proper pull request merging, reviews, and a rollback plan. Capabilities: cap-merge-work. Replaces bi-18, bi-19, bi-20.
9. Check that the product does what was promised. Outcome: A validator or a product owner is able to check the product against the business intents as provided by the business. Capabilities: cap-validate-work. Replaces bi-10, bi-21, bi-22.
10. Learn from each piece of work and use it in the next. Outcome: A specifier, a builder, or a designer is able to learn and update the project context as well as the product model based on each piece of work that is delivered. Capabilities: cap-learn-work, cap-give-role-context, cap-keep-outside-answer, cap-keep-decision-trace, cap-offer-lesson-to-phoenix. Replaces bi-23, bi-24, bi-29, bi-30, bi-31.
11. See where the work stands. Outcome: Anyone on the team is able to see where an issue stands and which command comes next. Capabilities: cap-view-work, cap-view-executor. Replaces bi-25.
12. Run many pieces of work at once, across repositories. Outcome: An orchestrator is able to review the current work status, connecting through a product tracker, and run that work across several sessions and repositories. Capabilities: cap-view-orchestrator, cap-run-project-work, cap-work-outside-home, cap-issue-in-several-repositories, cap-keep-work-in-tracker. Replaces bi-35, bi-36, bi-37.
13. Set Garura up in a project, and take it out cleanly. Outcome: A user of Garura is able to install, update and remove it in their own product or a project folder. Capabilities: cap-install-garura, cap-uninstall-garura. Replaces bi-26, bi-27, bi-28.
14. Decide how much agents do alone, and trust what they did. Outcome: A builder or an orchestrator is able to define the different settings of how deep the product codifying methodology goes and where it stops for a person, and see proof that each run followed those settings. Capabilities: cap-stop-for-decision, cap-prove-run, cap-set-how-work-runs. Replaces bi-32, bi-33, bi-34.

What else holds:

- Each capability serves exactly one intent, and each of its features serves that same one.
- The proofs and limits of the old intents move into the intent that replaces them; none is lost.
- On a capability page and a feature page only the line that says which intent it serves changes. No other text, and no capability's or feature's stage, changes.
- Three outcomes ask for more than Garura does today. Each of these three intent pages notes what is not met yet, and no feature is written for it now, as the product owner will add that later: 2 (a surface that is an agent interface or an API: today only screens are designed), 6 (a defect that no feature covers goes to /specify-product first), 9 (the check is against the features' criteria, not the business intents themselves).

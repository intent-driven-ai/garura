(The person's words as typed, except that the names of real people are replaced by their roles, "the team lead" and "the new developer", because this repository is public. Typos are kept: "Karur" and "Garud"/"Garuda" mean Garura.)

10. each task that agent can do needs a claim. the claims we re building right now are: read the event queue, send status of your current jobs, use the argus tool
11. an admin approves it. for now build an auto approval
12. an admin can pre-approve it.

Technically, for 11 and 1, think of a use case. I am onboarding a new person to use Karur. They have to install it somewhere. How do they get the installation? They go back and tell their team lead, architect, or somebody, saying, "Oh, can you please give me an instance of the Karur?" They give this person a prompt: "Run this prompt on your Claude, Codex, Copilot, wherever."

Somebody joins my team, let's say the new developer joins my team. She comes back and says, "[the team lead], can I get access to Garuda? I have my Claude ready." I said, "Yeah, give me a second." I run something, get a prompt, and give it to the new developer: "run this thing." She runs the prompt in the Claude code. It installs Garuda on the machine, sets up the Phoenix memory tool, and sets up the agent. As the agent is being set up, it goes back and connects to Argus because I have told it against which Argus setup it's going to work.

Now the Argus knows that the new developer is going to be requesting because the identity ID has been given and the agent is pre-registered.

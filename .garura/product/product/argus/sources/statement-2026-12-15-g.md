(The person's words as typed. "Garud", "Garur", "Garuda" mean Garura; "Argos" means Argus.)

No, setting up Argos agent install is not Garud's responsibility. Once Garud is done, we would now, because we still have to do ship and deploy for Garud, and this is the answer for ship and deploy, which I have been thinking about.
1. Once we're ready to deploy Garud, we're going to go back and put it under Argos on the same server. When somebody says, "I want to install Garud," I actually go back and pick the version of Garud that they need, along with the Argus agent, and give them a single script. Garud cannot know about the coding agent. Argus works as a coding agent separately. It understands Garud so that it can read the session projects and whatnot and stuff that it is working in, but it is not built into Garud.
2. We actually build that agent in Garud itself as hooks and whatnot and stuff, so that every time an action is taken, what needs to be done is doing itself.
The reason I'm balancing it out is that if you keep it truly independent, then somebody who may be using any Claude Code or others can just send the code, or somebody can check out project names however they want to, and it will be hard to track it out. If we put it into Garud, then all the hooks and stuff and things can be configured to work with the Argus tool:
- what to send
- when to send
- when the events are to be fired
- how the pieces have to go in
We need to think through which of the two designs would make a lot more sense.

Sending job events, keeping up the events, is all part of the agent. It is not part of Garur. Let's be very clear: there is an Argus agent which will do all of these pieces. The only question is: is the Argus agent sitting inside of Garur, or is it an agent that is installed on a user's laptop?

13. yes from argus
14. different queue for agent.. one thread can send events, and other continues to read

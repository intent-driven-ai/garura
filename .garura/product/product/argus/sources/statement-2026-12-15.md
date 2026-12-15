1. argus is used by users of garura on their laptop. later stage, we can put this as a tool on a hosted env, but nothing on that now. yes your proposes answer is right too
2. swipe right means that the proposal in argus is accepted. in case of product model, the acceptance means that the changes recommended into product model . when it comes to other types liek aDR it can also mean, adr is appoved. so a) swipe right or left can mean different based on the what the card shows. now back to product model, if an update is showed and it has an open bug, that right is accepting that state with bug
3. dragging? the question isnt clear to me

yes dragigng is allowed.

now this is very importnat. we will be building a server and that server shoudl show all the agents that are running and which jobs they are performing.. ana planned, running right now etc. etc.
so this changes my answer to 1) too. the argus is a tool that is build on a server and it runs on an Ip on a server. the garura should connect to this server and then use the tool. garura -> should be able to send events to -> argus and argus will show its updates. argus cant talk to the local machiens - but it can queue events for clients to request the comms is only 1 way.

in current version, the argus is installed locally, or during a config, we can give a link to the server and garura can use that.

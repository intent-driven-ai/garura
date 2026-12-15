# Finding what a product lets people and other systems reach

## When this applies

**Applies** when the product model of a product that exists is built from its code: a product manager maps what a
user or another system can reach before any feature is written down. **Does not apply** to a brief with no code
behind it, or to a review of code against a model that is there already.

A capability starts where someone from outside reaches the product. Start there, never from the folders: folders show
how it is built, not what it does.

## Where to look, by the kind of project

- **A web app or a mobile app:** the screens a person can open, and the routes that serve them. The router's table, or
  the folder the framework reads its pages from, lists them.
- **A service with an interface:** each public operation of its interface, from its route table or its interface
  description, and the ones only another of the product's own services calls left out.
- **A service that listens:** each event, queue or topic it consumes, from where it subscribes.
- **Timed work:** each job and when it runs, from the scheduler's table or the deployment that starts it.
- **A command-line tool:** each command and its flags, from the parser that reads them.
- **A library:** each public function or type that the package exports; the rest is how it is built.
- **A data pipeline:** what it reads in and what it writes out at each end.

## Follow it through

- From each entry, follow the calls and the events it sends, into the other services and the other repositories,
  until the product answers or stores something. Cite each step with its file and line.
- One capability that runs through several services is one entry that cites each of them.
- A call from one of the product's services to another is evidence of how a capability works. It is never a
  capability of its own.
- Count the tests that reach each entry: they show what is proved today.
- Write down what you leave out, and why: generated code, code nothing reaches, tools of the team.

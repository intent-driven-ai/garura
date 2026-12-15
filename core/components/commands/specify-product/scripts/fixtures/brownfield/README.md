A made-up shop that already exists, for the tests of /specify-product --from-code (test_from_code.py). The tests copy
`shop/` into a new project and make it a git repository. It has two services and one document that is out of date:

- `orders/` takes an order from the basket (a route a shopper reaches) and tells payments about it (an event).
- `payments/` takes the money when it hears of an order, and settles the day's payments each night (a timed job). It
  charges a second time when the first try times out: a suspected defect.
- `docs/ordering.md` says an order holds at most 50 items (the code says 20) and that shoppers can ask for a refund
  (no code does that).

`practice-finding-entry-points.md` is the draft of a practice page for Phoenix context, proposed with the change. It is
not in any tier of the context.

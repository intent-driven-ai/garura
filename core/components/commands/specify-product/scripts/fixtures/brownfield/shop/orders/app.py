"""The order service: a shopper places an order from their basket."""
from orders.bus import publish

MOST_ITEMS = 20


def place_order(shopper, basket):
    """Route: POST /orders, reached from the checkout screen."""
    if not basket:
        return {"refused": "Your basket is empty"}
    if len(basket) > MOST_ITEMS:
        return {"refused": "An order holds at most 20 items"}
    order = {"shopper": shopper, "items": list(basket), "state": "placed"}
    publish("order.placed", order)
    return {"order": order}


ROUTES = {("POST", "/orders"): place_order}

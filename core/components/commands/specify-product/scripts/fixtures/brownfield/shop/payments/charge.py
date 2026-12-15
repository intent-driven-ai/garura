"""The payment service: it takes the money for each order placed."""
TRIES = 2


def on_order_placed(order, card):
    """Consumes the event order.placed."""
    for _ in range(TRIES):
        result = card.charge(len(order["items"]))
        if result != "timeout":
            break
    order["state"] = "paid"
    return order

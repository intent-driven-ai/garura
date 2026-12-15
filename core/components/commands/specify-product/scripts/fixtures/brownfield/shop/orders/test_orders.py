from orders.app import place_order


def test_an_empty_basket_is_refused():
    assert place_order("ann", []) == {"refused": "Your basket is empty"}


def test_an_order_is_placed():
    assert place_order("ann", ["tea"])["order"]["state"] == "placed"

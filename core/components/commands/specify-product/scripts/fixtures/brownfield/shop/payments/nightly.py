"""Runs each night at 02:00: settles the payments of the day."""


def settle_the_day(payments):
    return sum(p["amount"] for p in payments if p["state"] == "paid")

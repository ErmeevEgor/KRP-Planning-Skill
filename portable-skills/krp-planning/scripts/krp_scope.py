"""Independent arithmetic checks. Use Decimal for hours and money."""
from decimal import Decimal as D


def selected(rows):
    total = D(0)
    seen = set()
    for key, enabled, hours in rows:
        if key in seen or enabled not in (0, 1):
            raise ValueError(key)
        seen.add(key)
        if enabled:
            if hours is None or hours < 0:
                raise ValueError(key)
            total += hours
    return total


def split(hours, shares):
    if hours < 0 or len(shares) != 3 or min(shares) < 0 or sum(shares) != 100:
        raise ValueError("Invalid cycle or percentages")
    return tuple(D(hours) * p / 100 for p in shares)


def variance(planned, rate, amount, paid=None, reason=""):
    if paid is None:
        paid = planned
    if paid != planned and not reason.strip():
        raise ValueError("Explain billing exception")
    return (D(paid) * rate - amount).quantize(D("0.01"))

"""Reference calculations for the KRP pricing profile. Inputs are Decimal or int."""
from decimal import Decimal as D, ROUND_FLOOR, ROUND_CEILING


def bounds(rows, rate=None):
    """Rows: price, is_audit, optional relative downside and upside."""
    low = base = high = D(0)
    if rate is not None and rate <= 0:
        raise ValueError("Rate must be positive")
    for price, audit, down, up in rows:
        default = D(0) if audit else D("0.20")
        down = default if down is None else down
        up = default if up is None else up
        if price is None or price < 0 or not 0 <= down <= 1 or up < 0:
            raise ValueError("Incomplete or invalid estimate")
        lo = price * (1 - down)
        hi = price * (1 + up)
        if rate is not None:
            fixed = lo == hi
            lo = (D(lo) / rate).to_integral_value(rounding=ROUND_CEILING if fixed else ROUND_FLOOR) * rate
            hi = (D(hi) / rate).to_integral_value(rounding=ROUND_CEILING) * rate
        low += lo
        base += price
        high += hi
    return low, base, high


def management(hours, events, inclusive=False, fraction=D("0.10")):
    if min(hours, events, fraction) < 0:
        raise ValueError("Negative input")
    budget = hours * fraction
    return max(events, budget) if inclusive else events + budget


def distribute(weights, total, quantum=D("0.01")):
    """Return allocations or None to keep management separate."""
    if total < 0 or any(w < 0 for w in weights):
        raise ValueError("Negative input")
    denominator = sum(weights)
    if not denominator:
        return None
    remaining = D(total)
    amounts = []
    for weight in weights:
        share = min(remaining, (D(total)*weight/denominator).quantize(quantum))
        amounts.append(share)
        remaining -= share
    last = max(i for i, w in enumerate(weights) if w)
    amounts[last] += remaining
    return amounts

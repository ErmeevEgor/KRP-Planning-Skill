"""Pure-Python helpers for testing KRP calendar math.

The skill itself should use spreadsheet formulas when authoring a Sheet.
These helpers exist only as executable examples/tests of the intended logic.
"""
from __future__ import annotations

from datetime import date, timedelta
import math
from typing import Iterable


def daily_capacity(fte: float, standard_day_hours: float = 8.0) -> float:
    if fte <= 0:
        raise ValueError("FTE must be > 0")
    return standard_day_hours * fte


def effective_task_fte(stream_fte: float, parallelism_limit: float = 1.0) -> float:
    """Return FTE that can actually be applied to one task.

    A team may have stream_fte > 1, but a single task is capped by its
    confirmed parallelism_limit. Default is 1 FTE (safe for an indivisible task).
    """
    if stream_fte <= 0:
        raise ValueError("FTE must be > 0")
    if parallelism_limit <= 0:
        raise ValueError("parallelism_limit must be > 0")
    return min(stream_fte, parallelism_limit)


def duration_workdays(
    hours: float,
    fte: float,
    standard_day_hours: float = 8.0,
    parallelism_limit: float = 1.0,
) -> int:
    if hours <= 0:
        return 0
    task_fte = effective_task_fte(fte, parallelism_limit)
    return math.ceil(hours / daily_capacity(task_fte, standard_day_hours))


def is_workday(day: date, holidays: Iterable[date] = ()) -> bool:
    holiday_set = set(holidays)
    return day.weekday() < 5 and day not in holiday_set


def next_workday(day: date, holidays: Iterable[date] = ()) -> date:
    current = day + timedelta(days=1)
    holiday_set = set(holidays)
    while current.weekday() >= 5 or current in holiday_set:
        current += timedelta(days=1)
    return current


def finish_date_inclusive(start: date, duration_days: int, holidays: Iterable[date] = ()) -> date | None:
    if duration_days <= 0:
        return None
    holiday_set = set(holidays)
    current = start
    counted = 0
    while True:
        if current.weekday() < 5 and current not in holiday_set:
            counted += 1
            if counted == duration_days:
                return current
        current += timedelta(days=1)


def networkdays(start: date, finish: date, holidays: Iterable[date] = ()) -> int:
    if finish < start:
        return 0
    holiday_set = set(holidays)
    current = start
    total = 0
    while current <= finish:
        if current.weekday() < 5 and current not in holiday_set:
            total += 1
        current += timedelta(days=1)
    return total

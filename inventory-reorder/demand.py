"""Demand data: load the core 90-day series and generate extra samples.

Generating samples is Algorithm 2 in design/pseudocode.md.
"""

from pathlib import Path

import numpy as np
from openpyxl import load_workbook

from simulation import is_whole_number

DAYS = 90
# Average daily demand for each weekday, Monday first, as stated in the
# dataset's README (the distribution the course used to generate it).
WEEKDAY_MEANS = [14, 13, 14, 16, 20, 26, 22]
WORKBOOK = Path(__file__).parent / "data" / "SA3_Case3_InventoryDemand.xlsx"


def load_core_demand(path=WORKBOOK):
    """Return the Demand column of the Demand_Core sheet as a list of ints.

    Only the Demand column is read. ExpectedDemand is ignored because the
    store does not know it in advance. Raises ValueError, naming the day,
    if a value is blank, not a whole number or negative, or if there are
    not exactly 90 days.
    """
    book = load_workbook(path, read_only=True)
    try:
        rows = list(book["Demand_Core"].iter_rows(values_only=True))
    finally:
        book.close()                         # release the file
    if not rows:
        raise ValueError("Demand_Core sheet is empty")
    header = list(rows[0])
    if "Demand" not in header:
        raise ValueError("Demand_Core has no column headed 'Demand'")
    column = header.index("Demand")

    values = [row[column] if column < len(row) else None
              for row in rows[1:]]
    while values and values[-1] is None:     # ignore empty rows at the end
        values.pop()

    demand = []
    for day, value in enumerate(values, start=1):
        if value is None:
            raise ValueError(f"day {day}: demand is blank")
        if not is_whole_number(value):
            raise ValueError(f"day {day}: demand {value!r} is not a "
                             f"whole number")
        if value < 0:
            raise ValueError(f"day {day}: demand {value} is negative")
        demand.append(int(value))

    if len(demand) != DAYS:
        raise ValueError(f"expected {DAYS} days of demand, "
                         f"found {len(demand)}")
    return demand


def daily_means(days=DAYS):
    """Return the average demand for each day, with day 1 a Monday."""
    return [WEEKDAY_MEANS[(day - 1) % 7] for day in range(1, days + 1)]


def generate_demand(seed, days=DAYS):
    """Draw one demand series from the dataset's stated distribution.

    Each day's demand is a random draw from a Poisson distribution whose
    mean is that weekday's average. The same seed always gives the same
    series.
    """
    if days < 1:
        raise ValueError("days must be at least 1")
    rng = np.random.default_rng(seed)
    return [int(x) for x in rng.poisson(daily_means(days))]


def generate_samples(count=100, first_seed=1, days=DAYS):
    """Return `count` demand series using seeds first_seed, first_seed+1, ...
    """
    if count < 1:
        raise ValueError("count must be at least 1")
    return [generate_demand(seed, days)
            for seed in range(first_seed, first_seed + count)]

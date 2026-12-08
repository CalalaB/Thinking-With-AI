"""Retail inventory reorder simulation (Skills Assignment 3, Case 3).

One script holding the whole prototype, merged from the small files it
was built and tested in (simulation.py, demand.py, search.py, run.py):

  Algorithm 1  simulate()          one reorder policy, day by day
  Algorithm 2  load_core_demand()  the 90-day course data
               generate_demand()   extra samples from the stated
                                   Poisson weekday distribution
  Algorithm 3  run_search()        all 167 policies over 100 samples
               choose_best()       the winner rule
               main()              run everything and save results

Usage, from the inventory-reorder folder:  python reorder_simulation.py
"""

import csv
import math
from numbers import Real
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

# ========================================================================
# ALGORITHM 1: SIMULATE ONE POLICY  (from simulation.py)
# ========================================================================

OPENING_STOCK = 120   # units on hand at the start of day 1 (dataset default)
LEAD_TIME = 5         # days from placing an order to receiving it
HOLDING_COST = 0.04   # $ per unit per day, charged on end-of-day stock
ORDER_COST = 60       # $ per order placed
LOST_SALE_COST = 18   # $ per unit of demand that could not be met


def is_whole_number(value):
    """True for 3 or 3.0; False for 2.5, True/False, text, NaN or inf."""
    return (isinstance(value, Real) and not isinstance(value, bool)
            and math.isfinite(value) and value == int(value))


def check_whole(name, value, minimum):
    """Raise ValueError unless value is a whole number >= minimum."""
    if not is_whole_number(value) or value < minimum:
        raise ValueError(f"{name} must be a whole number of at least "
                         f"{minimum} (got {value!r})")


def simulate(demand, rop, q, opening_stock=OPENING_STOCK,
             lead_time=LEAD_TIME):
    """Run one (reorder point, order quantity) policy over daily demand.

    demand        -- list of daily demand, one number per day (day 1 first)
    rop           -- reorder point: order when inventory position is at
                     or below this
    q             -- order quantity: units ordered each time
    opening_stock -- units on hand at the start of day 1, nothing on order
    lead_time     -- an order placed on the evening of day d arrives on
                     the morning of day d + lead_time

    Returns a dictionary with stockout_days, avg_inventory, total_cost
    and orders_placed. Raises ValueError if demand is empty or any input
    is not a whole number in its allowed range.
    """
    n = len(demand)
    if n == 0:
        raise ValueError("demand must contain at least one day")
    for day, value in enumerate(demand, start=1):
        check_whole(f"demand on day {day}", value, 0)
    check_whole("rop", rop, 0)
    check_whole("q", q, 1)
    check_whole("opening_stock", opening_stock, 0)
    check_whole("lead_time", lead_time, 1)   # 0 would never be received

    on_hand = opening_stock
    pipeline = []      # orders on their way, each as (arrival_day, quantity)
    stockout_days = 0
    lost_units = 0
    orders_placed = 0
    total_end_stock = 0

    for day in range(1, n + 1):
        # Morning: receive every order due today.
        for arrival_day, qty in pipeline:
            if arrival_day == day:
                on_hand += qty
        pipeline = [(arrival_day, qty) for (arrival_day, qty) in pipeline
                    if arrival_day != day]

        # Daytime: sell as much as stock allows; unmet demand is lost.
        todays_demand = demand[day - 1]  # lists count from 0, days from 1
        sold = min(on_hand, todays_demand)
        unmet = todays_demand - sold
        if unmet > 0:
            stockout_days += 1
            lost_units += unmet
        on_hand -= sold
        total_end_stock += on_hand

        # Evening: review inventory position, place at most one order.
        position = on_hand + sum(qty for (_, qty) in pipeline)
        if position <= rop:
            # Counts as placed even if it would arrive after day n.
            pipeline.append((day + lead_time, q))
            orders_placed += 1

    avg_inventory = total_end_stock / n
    total_cost = (total_end_stock * HOLDING_COST
                  + orders_placed * ORDER_COST
                  + lost_units * LOST_SALE_COST)

    return {
        "stockout_days": stockout_days,
        "avg_inventory": avg_inventory,
        "total_cost": total_cost,
        "orders_placed": orders_placed,
    }


# ========================================================================
# ALGORITHM 2: DEMAND DATA AND SAMPLES  (from demand.py)
# ========================================================================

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


# ========================================================================
# ALGORITHM 3: SEARCH THE GRID AND CHOOSE THE WINNER  (from search.py)
# ========================================================================

ROP_VALUES = range(40, 201, 10)   # reorder points 40, 50, ..., 200
Q_STEP = 25                       # order quantities go up in steps of 25
MIN_ORDER = 50                    # supplier's smallest accepted order
STORAGE_LIMIT = 400               # ROP + Q <= 400 keeps stock within limit
STOCKOUT_LIMIT = 3                # stockout days allowed in a 90-day run
MIN_PASSES = 90                   # runs (of 100) that must stay within it


def policy_grid():
    """Return every (rop, q) pair tested, all with ROP + Q <= 400."""
    return [(rop, q)
            for rop in ROP_VALUES
            for q in range(MIN_ORDER, STORAGE_LIMIT - rop + 1, Q_STEP)]


def evaluate_policy(rop, q, core_demand, samples, min_passes=MIN_PASSES):
    """Run one policy on the core data and on every sample.

    The core result is reported only. The policy qualifies if at least
    min_passes of the sample runs have no more than STOCKOUT_LIMIT
    stockout days. Averages are taken across the sample runs.
    """
    check_whole("rop", rop, 0)
    check_whole("q", q, 1)
    if q < MIN_ORDER:
        raise ValueError(f"q must be at least the supplier minimum "
                         f"of {MIN_ORDER} (got {q})")
    if rop + q > STORAGE_LIMIT:
        raise ValueError(f"rop + q must be at most {STORAGE_LIMIT} "
                         f"(got {rop} + {q} = {rop + q})")
    samples = list(samples)                  # accept any sequence
    if not samples:
        raise ValueError("samples must contain at least one demand series")
    check_whole("min_passes", min_passes, 0)
    if min_passes > len(samples):
        raise ValueError(f"min_passes ({min_passes}) is more than the "
                         f"number of samples ({len(samples)}), so no "
                         f"policy could ever qualify")
    if any(len(sample) != len(core_demand) for sample in samples):
        raise ValueError("every sample must have as many days as the "
                         "core demand, so the stockout limit means the "
                         "same thing in every run")

    try:
        core = simulate(core_demand, rop, q)
    except ValueError as error:
        raise ValueError(f"core demand: {error}") from error
    runs = []
    for number, sample in enumerate(samples, start=1):
        try:
            runs.append(simulate(sample, rop, q))
        except ValueError as error:
            raise ValueError(f"sample {number}: {error}") from error
    passes = sum(1 for run in runs
                 if run["stockout_days"] <= STOCKOUT_LIMIT)
    count = len(runs)

    return {
        "rop": rop,
        "q": q,
        "core_stockout_days": core["stockout_days"],
        "core_avg_inventory": core["avg_inventory"],
        "core_total_cost": core["total_cost"],
        "core_orders_placed": core["orders_placed"],
        "passes": passes,
        "mean_stockout_days": sum(r["stockout_days"] for r in runs) / count,
        "mean_avg_inventory": sum(r["avg_inventory"] for r in runs) / count,
        "mean_total_cost": sum(r["total_cost"] for r in runs) / count,
        "qualifies": passes >= min_passes,
    }


def run_search(core_demand, samples, grid=None):
    """Evaluate every policy in the grid; return one result per policy."""
    if grid is None:
        grid = policy_grid()
    if not grid:
        raise ValueError("grid must contain at least one policy")
    return [evaluate_policy(rop, q, core_demand, samples)
            for rop, q in grid]


def choose_best(results):
    """Return the best qualifying policy, or None if none qualifies.

    Lowest mean average inventory wins; ties go to fewer mean stockout
    days, then to the lower reorder point, then to the smaller order
    quantity, so the winner never depends on the order of the results.
    """
    candidates = [r for r in results if r["qualifies"]]
    if not candidates:
        return None
    return min(candidates, key=lambda r: (r["mean_avg_inventory"],
                                          r["mean_stockout_days"],
                                          r["rop"],
                                          r["q"]))


# ========================================================================
# RUN THE FULL SEARCH  (from run.py)
# ========================================================================

RESULTS_FILE = Path(__file__).parent / "results" / "results.csv"
SAMPLE_COUNT = 100
FIRST_SEED = 1

COLUMNS = ["rop", "q", "qualifies", "passes",
           "mean_stockout_days", "mean_avg_inventory", "mean_total_cost",
           "core_stockout_days", "core_avg_inventory", "core_total_cost",
           "core_orders_placed"]


def save_results(results, path):
    """Write one row per policy to a CSV file, rounding money and
    averages to 2 decimal places."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        for result in results:
            writer.writerow({column: round(result[column], 2)
                             if isinstance(result[column], float)
                             else result[column]
                             for column in COLUMNS})


def describe(best, results):
    """Return the printed summary as a list of lines."""
    qualifying = sum(1 for r in results if r["qualifies"])
    lines = [
        f"Policies tested: {len(results)}",
        f"Demand samples per policy: {SAMPLE_COUNT} "
        f"(seeds {FIRST_SEED}-{FIRST_SEED + SAMPLE_COUNT - 1})",
        f"Qualifying (<= {STOCKOUT_LIMIT} stockout days in at least "
        f"{MIN_PASSES} of {SAMPLE_COUNT} runs): {qualifying}",
        "",
    ]
    if best is None:
        lines.append("No tested policy meets the stockout requirement.")
        return lines
    lines += [
        f"Best policy: reorder point {best['rop']}, "
        f"order quantity {best['q']}",
        f"  Across the {SAMPLE_COUNT} samples: "
        f"{best['mean_avg_inventory']:.1f} units held on average, "
        f"{best['mean_stockout_days']:.2f} stockout days, "
        f"${best['mean_total_cost']:,.2f} total cost "
        f"({best['passes']} of {SAMPLE_COUNT} runs within the limit)",
        f"  On the core 90 days: "
        f"{best['core_avg_inventory']:.1f} units held on average, "
        f"{best['core_stockout_days']} stockout days, "
        f"{best['core_orders_placed']} orders, "
        f"${best['core_total_cost']:,.2f} total cost",
    ]
    return lines


def main(output=RESULTS_FILE):
    """Run the search, print the summary, save the CSV, return the best."""
    core = load_core_demand()
    samples = generate_samples(count=SAMPLE_COUNT, first_seed=FIRST_SEED)
    results = run_search(core, samples, policy_grid())
    best = choose_best(results)
    save_results(results, output)
    for line in describe(best, results):
        print(line)
    print(f"\nAll results saved to {output}")
    return best


if __name__ == "__main__":
    main()

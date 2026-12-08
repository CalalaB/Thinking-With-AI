"""Search the grid of reorder policies and choose the best one.

This is Algorithm 3 in design/pseudocode.md.
"""

from simulation import check_whole, simulate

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

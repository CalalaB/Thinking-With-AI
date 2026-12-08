"""Simulate one reorder policy day by day.

This is Algorithm 1 in design/pseudocode.md.
"""

import math
from numbers import Real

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

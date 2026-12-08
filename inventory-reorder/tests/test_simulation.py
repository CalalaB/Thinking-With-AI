"""Edge-case tests for simulate() (Algorithm 1).

Each test uses a short made-up demand list, small enough to trace by
hand. Every input is given explicitly, and the comments show the hand
trace that gives the expected values. No test uses random numbers, so
every run gives the same result.
Run from the inventory-reorder folder with:  python -m pytest
"""

import pytest

from reorder_simulation import policy_grid, simulate, simulate_weekly


def test_demand_equal_to_stock_is_not_a_stockout():
    # Day 1: 10 on hand, demand 10 -> sells all 10, nothing unmet.
    result = simulate([10], rop=0, q=50, opening_stock=10, lead_time=1)
    assert result["stockout_days"] == 0
    assert result["avg_inventory"] == 0


def test_demand_above_stock_is_a_stockout_with_lost_sales():
    # Inputs: opening stock 10, ROP 0, Q 50, lead time 1, demand 15.
    # Day 1: sells 10, 5 units lost -> 1 stockout day.
    # Ends at 0; position 0 <= ROP 0, so one order of 50 is placed
    # (due day 2, after the 1-day run).
    # Cost = 0 end-of-day stock x $0.04 + 1 order x $60
    #        + 5 lost x $18 = $150.
    result = simulate([15], rop=0, q=50, opening_stock=10, lead_time=1)
    assert result["stockout_days"] == 1
    assert result["orders_placed"] == 1
    assert result["total_cost"] == pytest.approx(150)


def test_order_arrives_exactly_lead_time_days_later():
    # Inputs: opening stock 5, ROP 5, Q 50, lead time 2, demand 0 x 4.
    # Day 1: position 5 <= 5 -> order 50, due on the morning of day 3.
    # End-of-day stock:
    #   day 1 = 5, day 2 = 5 (not arrived yet),
    #   day 3 = 5 + 50 = 55, day 4 = 55
    # Average = (5 + 5 + 55 + 55) / 4 = 120 / 4 = 30.
    # If it arrived a day early (day 2): (5 + 55 + 55 + 55) / 4 = 42.5.
    result = simulate([0, 0, 0, 0], rop=5, q=50, opening_stock=5,
                      lead_time=2)
    assert result["orders_placed"] == 1
    assert result["avg_inventory"] == pytest.approx(30)


def test_order_due_after_the_run_still_counts_as_placed():
    # Inputs: opening stock 5, ROP 5, Q 50, lead time 5, demand 0 x 2.
    # Day 1: order 50, due day 6. The stock does not arrive within the
    # 2-day simulation (it is still in the pipeline when the run ends).
    # End-of-day stock: 5, 5 -> average 5.
    # Cost = 10 x $0.04 + 1 order x $60 = $60.40.
    result = simulate([0, 0], rop=5, q=50, opening_stock=5, lead_time=5)
    assert result["orders_placed"] == 1
    assert result["avg_inventory"] == pytest.approx(5)
    assert result["total_cost"] == pytest.approx(60.4)


def test_position_equal_to_reorder_point_triggers_an_order():
    # Inputs: opening stock 120, ROP 120, Q 50, lead time 5, demand 0.
    # Zero demand, so stock stays at exactly 120 = ROP. The order is
    # triggered by equality (position <= ROP), not by stock falling
    # below the ROP.
    result = simulate([0], rop=120, q=50, opening_stock=120, lead_time=5)
    assert result["orders_placed"] == 1


def test_inventory_position_prevents_duplicate_orders():
    # Inputs: opening stock 5, ROP 10, Q 50, lead time 3, demand 0 x 5.
    # Day 1: position 5 <= 10 -> order 50, due day 4.
    # Days 2-3: 5 on hand, but position = 5 + 50 = 55 > 10 -> no order.
    # Days 4-5: 55 on hand, position 55 > 10 -> no order.
    # (Using on_hand alone would order on days 1, 2 and 3.)
    # Note: this works because Q (50) lifts the position above the ROP
    # (10). With a small Q, the position could stay <= ROP and another
    # order would be placed the next evening, which is correct.
    result = simulate([0] * 5, rop=10, q=50, opening_stock=5, lead_time=3)
    assert result["orders_placed"] == 1


def test_at_most_one_order_per_evening():
    # Inputs: opening stock 0, ROP 100, Q 50, lead time 10, demand 0.
    # After one order the position is 50, still <= 100, but only one
    # order may be placed per evening.
    # (Ordering until above the ROP would place 3 orders.)
    result = simulate([0], rop=100, q=50, opening_stock=0, lead_time=10)
    assert result["orders_placed"] == 1


def test_three_day_hand_trace():
    # Inputs: opening stock 10, ROP 0, Q 50, lead time 1, demand 5 x 3.
    # Day 1: 10 - 5 = 5 left; position 5 > ROP 0, no order.
    # Day 2: 5 - 5 = 0 left; position 0 <= 0, order 50 due day 3.
    # Day 3: receive 50, sell 5, 45 left.
    # Average = (5 + 0 + 45) / 3 = 16.67; cost = 50 x 0.04 + $60 = $62.
    result = simulate([5, 5, 5], rop=0, q=50, opening_stock=10,
                      lead_time=1)
    assert result["stockout_days"] == 0
    assert result["orders_placed"] == 1
    assert result["avg_inventory"] == pytest.approx(50 / 3)
    assert result["total_cost"] == pytest.approx(62)


def test_defaults_are_opening_stock_120_and_lead_time_5():
    # Inputs: ROP 120, Q 50, demand 0 x 7; opening stock and lead time
    # left to their defaults.
    # Day 1: 120 on hand (default opening stock) <= ROP 120 -> order 50,
    # due day 1 + 5 = day 6 (default lead time).
    # Days 2-7: position 170 > 120 -> no more orders.
    # End-of-day stock: days 1-5 = 120, days 6-7 = 170.
    # Total = 5 x 120 + 2 x 170 = 940; average = 940 / 7 = 134.29.
    # Cost = 940 x $0.04 + 1 order x $60 = $97.60.
    # (A lead time of 4 would give 4 x 120 + 3 x 170 = 990.)
    result = simulate([0] * 7, rop=120, q=50)
    assert result["orders_placed"] == 1
    assert result["avg_inventory"] == pytest.approx(940 / 7)
    assert result["total_cost"] == pytest.approx(97.6)


def test_empty_demand_raises_a_clear_error():
    # No days to simulate: average inventory would divide by zero, so
    # simulate() refuses the input with a clear message instead.
    with pytest.raises(ValueError, match="at least one day"):
        simulate([], rop=10, q=50)


def test_due_order_received_while_later_orders_stay_in_pipeline():
    # Inputs: opening stock 0, ROP 100, Q 10, lead time 2, demand 0 x 4.
    # Position stays <= 100, so one order is placed every evening:
    #   day 1 -> due day 3, day 2 -> due day 4,
    #   day 3 -> due day 5, day 4 -> due day 6.
    # Day 3 morning: the day-1 order arrives; the day-2 order is not due
    # yet and must stay in the pipeline.
    # End-of-day stock: 0, 0, 10, 20 -> average 30 / 4 = 7.5.
    # (Receiving every pipeline order on day 3 would give 0, 0, 20, 20.)
    result = simulate([0] * 4, rop=100, q=10, opening_stock=0,
                      lead_time=2)
    assert result["orders_placed"] == 4
    assert result["avg_inventory"] == pytest.approx(7.5)


# --- Invalid inputs -------------------------------------------------------
# Each of these used to run silently and give wrong results (or crash
# with an unclear message). simulate() now refuses them by name.

@pytest.mark.parametrize("bad_day", [-3, 2.5, "5", True, float("nan")])
def test_invalid_demand_value_is_rejected(bad_day):
    # -3 used to make stock go up; 2.5 sold half a unit; "5" crashed.
    with pytest.raises(ValueError, match="demand on day 2"):
        simulate([5, bad_day, 5], rop=0, q=50, opening_stock=10,
                 lead_time=1)


@pytest.mark.parametrize("q", [0, -10, 12.5])
def test_invalid_order_quantity_is_rejected(q):
    # q = 0 used to charge $60 every evening for an empty order;
    # q = -10 used to remove stock when the "order" arrived.
    with pytest.raises(ValueError, match="q must be"):
        simulate([0, 0], rop=100, q=q, opening_stock=0, lead_time=1)


@pytest.mark.parametrize("lead_time", [0, -1, 2.5])
def test_invalid_lead_time_is_rejected(lead_time):
    # 0 or 2.5 used to create an order that never arrived but stayed in
    # the pipeline forever, blocking every later order.
    with pytest.raises(ValueError, match="lead_time must be"):
        simulate([5] * 4, rop=5, q=50, opening_stock=10,
                 lead_time=lead_time)


def test_negative_opening_stock_is_rejected():
    with pytest.raises(ValueError, match="opening_stock must be"):
        simulate([0], rop=0, q=50, opening_stock=-10, lead_time=1)


def test_negative_reorder_point_is_rejected():
    # A negative ROP can never be reached, so it is not a real policy.
    with pytest.raises(ValueError, match="rop must be"):
        simulate([5], rop=-1, q=50, opening_stock=10, lead_time=1)


def test_whole_numbers_stored_as_decimals_are_accepted():
    # 5.0 is still a whole number (e.g. read from a spreadsheet).
    result = simulate([5.0, 5.0], rop=0.0, q=50.0, opening_stock=10.0,
                      lead_time=1.0)
    assert result["stockout_days"] == 0


def test_numpy_whole_numbers_are_accepted():
    # The demand generator uses NumPy, so its number type must work too.
    import numpy as np
    result = simulate([np.int64(5)], rop=np.int64(0), q=50,
                      opening_stock=10, lead_time=1)
    assert result["avg_inventory"] == pytest.approx(5)


# --- Variable lead times (validation extension) -------------------------

def test_lead_times_from_a_list_are_used_in_turn_and_restart():
    # Inputs: opening stock 0, ROP 1000 (order every evening), Q 10,
    # lead times [1, 3], demand 0 x 4.
    #   order 1 (day 1) lead 1 -> arrives day 2
    #   order 2 (day 2) lead 3 -> arrives day 5 (after the run)
    #   order 3 (day 3) list restarts, lead 1 -> arrives day 4
    #   order 4 (day 4) lead 3 -> arrives day 7 (after the run)
    # End-of-day stock: 0, 10, 10, 20 -> average 40 / 4 = 10.
    # (Order 3 arrives before order 2: a later order can overtake.)
    result = simulate([0] * 4, rop=1000, q=10, opening_stock=0,
                      lead_time=[1, 3])
    assert result["orders_placed"] == 4
    assert result["daily_end_stock"] == [0, 10, 10, 20]


def test_two_orders_arriving_on_the_same_morning_are_both_received():
    # Lead times [2, 1]: order 1 (day 1) arrives day 3, order 2 (day 2)
    # also arrives day 3. Both must be added on day 3.
    # End-of-day stock: 0, 0, 20.
    result = simulate([0] * 3, rop=1000, q=10, opening_stock=0,
                      lead_time=[2, 1])
    assert result["daily_end_stock"] == [0, 0, 20]


def test_empty_lead_time_list_is_rejected():
    with pytest.raises(ValueError, match="at least one lead time"):
        simulate([0], rop=0, q=50, lead_time=[])


def test_invalid_lead_time_in_a_list_is_named():
    with pytest.raises(ValueError, match="lead time 2 must be"):
        simulate([0], rop=0, q=50, lead_time=[5, 0, 4])


# --- Extra outputs used for validation ----------------------------------

def test_daily_end_stock_and_max_on_hand_three_day_trace():
    # Same trace as test_three_day_hand_trace: ends 5, 0, 45.
    # Most stock held is 50, on day 3 after the delivery, before sales.
    result = simulate([5, 5, 5], rop=0, q=50, opening_stock=10,
                      lead_time=1)
    assert result["daily_end_stock"] == [5, 0, 45]
    assert result["max_on_hand"] == 50


def test_no_grid_policy_breaks_the_storage_limit_on_core_data():
    # ROP + Q <= 400 should keep stock on hand within 400; check every
    # one of the 167 grid policies on the core data.
    from reorder_simulation import load_core_demand
    core = load_core_demand()
    worst = max(simulate(core, rop, q)["max_on_hand"]
                for rop, q in policy_grid())
    assert worst <= 400


# --- Weekly baseline policy ---------------------------------------------

def test_weekly_baseline_orders_every_monday():
    # Inputs: 125 every Monday, defaults (120 on hand, lead time 5),
    # demand 0 x 8. Day 1 and day 8 are Mondays.
    #   day 1 order -> arrives day 6; day 8 order -> arrives day 13.
    # End-of-day stock: days 1-5 = 120, days 6-8 = 245.
    # Average = (5 x 120 + 3 x 245) / 8 = 1335 / 8 = 166.875.
    result = simulate_weekly([0] * 8, weekly_q=125)
    assert result["orders_placed"] == 2
    assert result["avg_inventory"] == pytest.approx(166.875)
    assert result["max_on_hand"] == 245


def test_weekly_baseline_rejects_zero_quantity():
    with pytest.raises(ValueError, match="weekly_q must be"):
        simulate_weekly([0] * 7, weekly_q=0)

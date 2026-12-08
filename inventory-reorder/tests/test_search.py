"""Tests for the search functions: the policy grid, evaluating a policy and the
winner rule. Small made-up samples keep every expected value traceable.
"""

import pytest

from reorder_simulation import (MIN_ORDER, STORAGE_LIMIT, choose_best,
                                evaluate_policy, policy_grid, run_search)

CALM = [0] * 4        # zero demand: 120 opening stock covers it
RUSH = [200] * 4      # 200 a day: stock runs out on day 1 -> 4 stockouts


# --- The grid -------------------------------------------------------------

def test_grid_has_167_policies():
    # ROP 40..200 in 10s; Q 50 up to 400 - ROP in 25s.
    # Q values per ROP: 40-50 -> 13, 60-70 -> 12, 80-100 -> 11,
    # 110-120 -> 10, 130-150 -> 9, 160-170 -> 8, 180-200 -> 7.
    # 2x13 + 2x12 + 3x11 + 2x10 + 3x9 + 2x8 + 3x7 = 167.
    grid = policy_grid()
    assert len(grid) == len(set(grid)) == 167


def test_every_policy_respects_the_limits():
    for rop, q in policy_grid():
        assert q >= MIN_ORDER
        assert rop + q <= STORAGE_LIMIT
        assert (q - MIN_ORDER) % 25 == 0
        assert 40 <= rop <= 200 and rop % 10 == 0


def test_grid_corners_are_included():
    grid = policy_grid()
    assert (40, 50) in grid        # smallest policy
    assert (40, 350) in grid       # largest Q for the lowest ROP
    assert (200, 200) in grid      # largest ROP, ROP + Q = 400 exactly
    assert (200, 225) not in grid  # would break the storage limit


# --- Evaluating one policy ------------------------------------------------

def test_exactly_90_passes_qualifies():
    # 90 calm runs (0 stockouts) + 10 rush runs (4 stockouts > 3).
    result = evaluate_policy(100, 100, CALM, [CALM] * 90 + [RUSH] * 10)
    assert result["passes"] == 90
    assert result["qualifies"] is True


def test_89_passes_does_not_qualify():
    result = evaluate_policy(100, 100, CALM, [CALM] * 89 + [RUSH] * 11)
    assert result["passes"] == 89
    assert result["qualifies"] is False


def test_exactly_3_stockout_days_still_passes():
    # 3 rush days then 1 calm day: stockouts on days 1-3 only.
    three = [200, 200, 200, 0]
    result = evaluate_policy(100, 100, CALM, [three] * 100)
    assert result["passes"] == 100


def test_averages_are_taken_across_the_sample_runs():
    # Calm runs: stock stays 120 -> avg inventory 120, 0 stockouts.
    # Rush runs: stock 0 every day -> avg inventory 0, 4 stockouts.
    # Half and half -> mean inventory 60, mean stockout days 2.
    result = evaluate_policy(100, 100, CALM, [CALM] * 50 + [RUSH] * 50)
    assert result["mean_avg_inventory"] == pytest.approx(60)
    assert result["mean_stockout_days"] == pytest.approx(2)


def test_core_result_is_reported_but_does_not_decide():
    # Core data is a rush (4 stockouts) but every sample is calm, so the
    # policy still qualifies.
    result = evaluate_policy(100, 100, RUSH, [CALM] * 100)
    assert result["core_stockout_days"] == 4
    assert result["qualifies"] is True


def test_empty_samples_are_rejected():
    with pytest.raises(ValueError, match="at least one demand series"):
        evaluate_policy(100, 100, CALM, [])


def test_run_search_returns_one_result_per_policy():
    grid = [(40, 50), (60, 75)]
    results = run_search(CALM, [CALM] * 100, grid=grid)
    assert [(r["rop"], r["q"]) for r in results] == grid


# --- Choosing the winner --------------------------------------------------

def result(rop, inventory, stockouts=0.0, qualifies=True):
    """A made-up search result with just the fields choose_best uses."""
    return {"rop": rop, "q": 100, "mean_avg_inventory": inventory,
            "mean_stockout_days": stockouts, "qualifies": qualifies}


def test_lowest_mean_inventory_wins():
    best = choose_best([result(100, 80), result(60, 50), result(80, 70)])
    assert best["rop"] == 60


def test_non_qualifying_policy_cannot_win_even_with_lower_inventory():
    best = choose_best([result(40, 10, qualifies=False), result(90, 70)])
    assert best["rop"] == 90


def test_tie_on_inventory_goes_to_fewer_stockouts():
    best = choose_best([result(80, 50, stockouts=1.2),
                        result(120, 50, stockouts=0.4)])
    assert best["rop"] == 120


def test_full_tie_goes_to_lower_reorder_point():
    best = choose_best([result(150, 50, 0.4), result(110, 50, 0.4)])
    assert best["rop"] == 110


def test_no_qualifying_policy_returns_none():
    assert choose_best([result(40, 10, qualifies=False)]) is None


def test_empty_results_return_none():
    assert choose_best([]) is None


# --- Invalid inputs found by probing ------------------------------------

def test_order_below_supplier_minimum_is_rejected():
    with pytest.raises(ValueError, match="supplier minimum of 50"):
        evaluate_policy(100, 25, CALM, [CALM] * 100)


def test_policy_over_storage_limit_is_rejected():
    # A custom grid passed to run_search could include one by mistake.
    with pytest.raises(ValueError, match="at most 400"):
        run_search(CALM, [CALM] * 100, grid=[(200, 225)])


def test_more_required_passes_than_samples_is_rejected():
    # 90 passes out of 10 samples is impossible; this used to make every
    # policy fail silently.
    with pytest.raises(ValueError, match="no policy could ever qualify"):
        evaluate_policy(100, 100, CALM, [CALM] * 10)


def test_samples_of_a_different_length_are_rejected():
    with pytest.raises(ValueError, match="as many days as the core"):
        evaluate_policy(100, 100, CALM, [CALM] * 99 + [[0] * 9])


# --- Edge cases from the second probe ------------------------------------

@pytest.mark.parametrize("rop, q, message", [
    ("abc", 100, "rop must be"),
    (None, 100, "rop must be"),
    (100, "abc", "q must be"),
    (100, None, "q must be"),
    (100, 75.5, "q must be"),
])
def test_text_blank_or_decimal_policy_values_are_rejected(rop, q, message):
    # Text or a blank used to crash with an unclear TypeError.
    with pytest.raises(ValueError, match=message):
        evaluate_policy(rop, q, CALM, [CALM] * 100)


def test_policy_on_the_limits_is_accepted():
    # q = 50 (supplier minimum) and ROP + Q = 400 exactly are both allowed.
    assert evaluate_policy(40, 50, CALM, [CALM] * 100)["qualifies"]
    assert evaluate_policy(200, 200, CALM, [CALM] * 100)["qualifies"]


def test_bad_sample_is_named_in_the_error():
    # Used to say only "day 2", not which of the 100 samples.
    samples = [CALM] * 56 + [[0, -1, 0, 0]] + [CALM] * 43
    with pytest.raises(ValueError, match="sample 57: demand on day 2"):
        evaluate_policy(100, 100, CALM, samples)


def test_bad_core_demand_is_named_in_the_error():
    with pytest.raises(ValueError, match="core demand: demand on day 3"):
        evaluate_policy(100, 100, [0, 0, "x", 0], [CALM] * 100)


def test_samples_can_be_any_sequence():
    # A generator used to crash with "has no len()".
    samples = (sample for sample in [CALM] * 100)
    assert evaluate_policy(100, 100, CALM, samples)["passes"] == 100


def test_zero_required_passes_qualifies_everything():
    result = evaluate_policy(100, 100, CALM, [RUSH] * 100, min_passes=0)
    assert result["qualifies"] is True


def test_empty_grid_is_rejected():
    # Used to return no results, which looked like "no policy qualifies".
    with pytest.raises(ValueError, match="at least one policy"):
        run_search(CALM, [CALM] * 100, grid=[])


def test_full_tie_goes_to_smaller_order_quantity_in_any_order():
    # Same inventory, stockouts and ROP: the smaller Q wins, whichever
    # comes first in the list (it used to depend on list order).
    def tied(q):
        return {"rop": 60, "q": q, "mean_avg_inventory": 50,
                "mean_stockout_days": 0, "qualifies": True}
    assert choose_best([tied(100), tied(75)])["q"] == 75
    assert choose_best([tied(75), tied(100)])["q"] == 75

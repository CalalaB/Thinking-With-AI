"""Tests for the run functions: the summary text and the saved results file."""

import csv

from reorder_simulation import COLUMNS, describe, main, save_results


def made_up(rop, q, qualifies=True):
    return {"rop": rop, "q": q, "qualifies": qualifies, "passes": 95,
            "mean_stockout_days": 0.123, "mean_avg_inventory": 48.031,
            "mean_total_cost": 2137.317, "core_stockout_days": 0,
            "core_avg_inventory": 48.506, "core_total_cost": 2094.64,
            "core_orders_placed": 32}


def test_saved_file_has_a_header_and_one_row_per_policy(tmp_path):
    path = tmp_path / "out" / "results.csv"     # folder made if missing
    save_results([made_up(40, 50), made_up(50, 75)], path)
    with open(path, newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 2
    assert list(rows[0]) == COLUMNS
    assert rows[1]["rop"] == "50" and rows[1]["q"] == "75"


def test_saved_decimals_are_rounded_to_2_places(tmp_path):
    path = tmp_path / "results.csv"
    save_results([made_up(40, 50)], path)
    with open(path, newline="") as file:
        row = next(csv.DictReader(file))
    assert row["mean_avg_inventory"] == "48.03"
    assert row["mean_stockout_days"] == "0.12"
    assert row["core_orders_placed"] == "32"     # whole numbers unchanged


def test_summary_names_the_best_policy():
    lines = describe(made_up(110, 50), [made_up(110, 50),
                                        made_up(40, 50, qualifies=False)])
    text = "\n".join(lines)
    assert "Policies tested: 2" in text
    assert ": 1" in lines[2]                      # 1 qualifying policy
    assert "reorder point 110, order quantity 50" in text
    assert "$2,137.32" in text


def test_summary_when_no_policy_qualifies():
    lines = describe(None, [made_up(40, 50, qualifies=False)])
    assert lines[-1] == "No tested policy meets the stockout requirement."


def test_full_run_on_the_real_data(tmp_path, capsys):
    # The whole pipeline: real workbook, 100 samples, 167 policies.
    path = tmp_path / "results.csv"
    best = main(output=path)
    assert (best["rop"], best["q"]) == (110, 50)
    with open(path, newline="") as file:
        assert len(list(csv.DictReader(file))) == 167
    assert "Best policy: reorder point 110" in capsys.readouterr().out

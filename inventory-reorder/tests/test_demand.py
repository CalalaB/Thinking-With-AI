"""Tests for the demand functions: loading the core data and generating
samples.

The loading edge cases build small made-up workbooks in a temporary
folder (pytest's tmp_path), so the real dataset is never changed.
"""

import pytest
from openpyxl import Workbook

from reorder_simulation import (DAYS, WEEKDAY_MEANS, daily_means,
                                generate_demand, generate_samples,
                                load_core_demand, load_demand,
                                load_lead_times)


def make_workbook(tmp_path, values, header="Demand",
                  sheet_name="Demand_Core"):
    """Save a workbook shaped like the dataset with the given demand."""
    book = Workbook()
    sheet = book.active
    sheet.title = sheet_name
    sheet.append(["Day", "Date", "Weekday", "ExpectedDemand", header,
                  "Event"])
    for day, value in enumerate(values, start=1):
        sheet.append([day, None, None, 14, value, None])
    path = tmp_path / "test.xlsx"
    book.save(path)
    return path


# --- Loading the real dataset -------------------------------------------

def test_core_demand_has_90_days_matching_the_workbook():
    # First four days of Demand_Core in the workbook: 13, 9, 9, 23.
    demand = load_core_demand()
    assert len(demand) == 90
    assert demand[:4] == [13, 9, 9, 23]
    assert sum(demand) == 1590      # mean 17.67 units a day


# --- Loading edge cases --------------------------------------------------

def test_valid_made_up_workbook_loads(tmp_path):
    path = make_workbook(tmp_path, [10] * 90)
    assert load_core_demand(path) == [10] * 90


def test_zero_demand_is_allowed(tmp_path):
    path = make_workbook(tmp_path, [0] * 90)
    assert load_core_demand(path) == [0] * 90


def test_whole_number_stored_as_decimal_is_accepted(tmp_path):
    # Excel often stores 12 as 12.0; that is still a whole number.
    path = make_workbook(tmp_path, [12.0] + [10] * 89)
    assert load_core_demand(path)[0] == 12


def test_decimal_demand_is_rejected(tmp_path):
    path = make_workbook(tmp_path, [12.5] + [10] * 89)
    with pytest.raises(ValueError, match="day 1: .* not a whole number"):
        load_core_demand(path)


def test_negative_demand_is_rejected(tmp_path):
    path = make_workbook(tmp_path, [10] * 4 + [-3] + [10] * 85)
    with pytest.raises(ValueError, match="day 5: demand -3 is negative"):
        load_core_demand(path)


def test_text_demand_is_rejected(tmp_path):
    path = make_workbook(tmp_path, ["abc"] + [10] * 89)
    with pytest.raises(ValueError, match="day 1: .* not a whole number"):
        load_core_demand(path)


def test_blank_day_in_the_middle_is_rejected(tmp_path):
    # Skipping the blank would shift every later day onto the wrong
    # weekday, so it must be an error.
    path = make_workbook(tmp_path, [10] * 45 + [None] + [10] * 45)
    with pytest.raises(ValueError, match="day 46: demand is blank"):
        load_core_demand(path)


def test_empty_rows_after_the_last_day_are_ignored(tmp_path):
    path = make_workbook(tmp_path, [10] * 90 + [None, None])
    assert len(load_core_demand(path)) == 90


def test_wrong_number_of_days_is_rejected(tmp_path):
    path = make_workbook(tmp_path, [10] * 89)
    with pytest.raises(ValueError, match="expected 90 days.*found 89"):
        load_core_demand(path)


def test_missing_demand_column_is_rejected(tmp_path):
    path = make_workbook(tmp_path, [10] * 90, header="Sales")
    with pytest.raises(ValueError, match="no column headed 'Demand'"):
        load_core_demand(path)


def test_empty_sheet_is_rejected(tmp_path):
    # Used to crash with a meaningless StopIteration error.
    book = Workbook()
    book.active.title = "Demand_Core"
    path = tmp_path / "empty.xlsx"
    book.save(path)
    with pytest.raises(ValueError, match="sheet is empty"):
        load_core_demand(path)


def test_header_only_sheet_is_rejected(tmp_path):
    path = make_workbook(tmp_path, [])
    with pytest.raises(ValueError, match="found 0"):
        load_core_demand(path)


def test_missing_sheet_is_rejected(tmp_path):
    path = make_workbook(tmp_path, [10] * 90, sheet_name="Demand_Promo")
    with pytest.raises(KeyError):
        load_core_demand(path)


def test_missing_file_is_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_core_demand(tmp_path / "no_such_file.xlsx")


# --- Generating samples --------------------------------------------------

def test_daily_means_wrap_around_the_week():
    # Day 8 is a Monday again, day 9 a Tuesday.
    assert daily_means(9) == WEEKDAY_MEANS + [14, 13]


def test_same_seed_gives_the_same_series():
    assert generate_demand(7) == generate_demand(7)


def test_different_seeds_give_different_series():
    assert generate_demand(1) != generate_demand(2)


def test_generated_series_is_90_whole_non_negative_numbers():
    demand = generate_demand(1)
    assert len(demand) == DAYS
    assert all(isinstance(d, int) and d >= 0 for d in demand)


def test_one_day_series_is_allowed():
    assert len(generate_demand(1, days=1)) == 1


@pytest.mark.parametrize("days", [0, -5])
def test_zero_or_negative_days_is_rejected(days):
    with pytest.raises(ValueError, match="days must be at least 1"):
        generate_demand(1, days=days)


def test_samples_use_seeds_1_to_100():
    samples = generate_samples()
    assert len(samples) == 100
    assert samples[0] == generate_demand(1)
    assert samples[99] == generate_demand(100)


@pytest.mark.parametrize("count", [0, -1])
def test_zero_or_negative_sample_count_is_rejected(count):
    with pytest.raises(ValueError, match="count must be at least 1"):
        generate_samples(count=count)


def test_samples_follow_the_weekday_pattern():
    # Across 100 samples (about 1,300 draws per weekday), each weekday's
    # average should be close to its stated mean, and Saturday should be
    # the busiest day.
    samples = generate_samples()
    for weekday, expected in enumerate(WEEKDAY_MEANS):
        values = [s[d] for s in samples for d in range(weekday, DAYS, 7)]
        assert sum(values) / len(values) == pytest.approx(expected, abs=1)
    saturday = [s[d] for s in samples for d in range(5, DAYS, 7)]
    tuesday = [s[d] for s in samples for d in range(1, DAYS, 7)]
    assert sum(saturday) / len(saturday) > sum(tuesday) / len(tuesday)


# --- Scenario sheets and variable lead times ----------------------------

@pytest.mark.parametrize("sheet", ["Demand_Promo", "Demand_HighVar",
                                   "Demand_Trend"])
def test_scenario_sheets_load_90_days(sheet):
    assert len(load_demand(sheet)) == 90


def test_promo_differs_from_core_only_in_promotion_week():
    # The README says Demand_Promo copies the core except days 50-56.
    core = load_core_demand()
    promo = load_demand("Demand_Promo")
    changed = [day for day in range(1, 91)
               if core[day - 1] != promo[day - 1]]
    assert changed and all(50 <= day <= 56 for day in changed)
    assert sum(promo[49:56]) > 2 * sum(core[49:56])


def test_variable_lead_times_load_in_order():
    lead_times = load_lead_times()
    assert len(lead_times) == 30
    assert lead_times[:5] == [6, 6, 6, 4, 7]
    assert all(3 <= value <= 9 for value in lead_times)

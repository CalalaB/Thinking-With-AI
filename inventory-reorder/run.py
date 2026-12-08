"""Run the full reorder-policy search and report the result.

Usage, from the inventory-reorder folder:  python run.py
Prints the best policy and saves every policy's results to
results/results.csv.
"""

import csv
from pathlib import Path

from demand import generate_samples, load_core_demand
from search import (MIN_PASSES, STOCKOUT_LIMIT, choose_best, policy_grid,
                    run_search)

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

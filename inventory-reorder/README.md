# Retail Inventory Reorder Simulation

Skills Assignment 3 (ENAI11-100 Thinking With AI), Case 3.

A retailer wants to know when to reorder a product to avoid both stockouts and overstocking, given variable daily demand. This project simulates 90 days of demand for one product and compares at least two reorder-point and reorder-quantity policies, reporting stockout days and average inventory holding.

## Folder layout

| Folder or file | What goes in it |
|---|---|
| `framing-notes.md` | Step 1: decomposition, decisions and assumptions |
| `design/` | Pseudocode or flowchart, written **before** any code |
| `data/` | The simulated 90-day demand series, and how it was generated |
| `results/` | Simulation output: stockout days and average inventory for each policy; `validation/` holds the baseline and scenario comparisons, charts, and `threshold_check.csv` (the winner under stockout limits of 0 to 5 days) |
| `interactive-site/` | Surfside Reorder Lab, an interactive companion page built on these results ([live version](https://claude.ai/artifact/RMmtRmbRyxbMLjpLvzeU3X)) |
| `Skills Assignment 3 - Calala Beckers.pdf` | The submitted report, with the assessment cover sheet |
| `ai-collaboration-log.md` | Every meaningful AI use, logged as the work happens |
| `reorder_simulation.py` | The prototype: simulation, demand data, grid search and winner rule in one script |
| `tests/` | 102 pytest tests (edge cases with hand traces, invalid inputs, an end-to-end run) |

## Running it

From this folder (needs Python 3 with numpy, openpyxl and pytest):

```
python reorder_simulation.py   # prints the best policy, saves results/results.csv
python -m pytest               # runs all the tests
```

The prototype was built and tested as four small files (`simulation.py`, `demand.py`, `search.py`, `run.py`) and then merged into `reorder_simulation.py`; the git history shows each step.

## Commit as you go

The task sheet asks for a visible git history that shows the work building up over time. Commit after each step (framing, design, data, each part of the code, testing) with a message that says what changed and why, rather than one big commit at the end.

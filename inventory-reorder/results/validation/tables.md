# Validation results

Generated from `reorder_simulation.py` on the course dataset. Samples: 100 demand series drawn from the stated Poisson weekday distribution, seeds 1–100.

## Table A: three policies across 100 samples and the core 90 days

| Policy | Runs within 3 stockout days | Mean stockout days | Worst run | Mean avg inventory | Mean orders | Mean total cost | Most stock held | Core: stockout days | Core: avg inventory | Core: orders | Core: total cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Winner (ROP 110, Q 50) | 100 / 100 | 0.34 | 2 | 48.0 | 32.4 | $2,137.32 | 120 | 0 | 48.5 | 32 | $2,094.64 |
| Cheapest cost (ROP 100, Q 275) | 100 / 100 | 0.37 | 3 | 148.3 | 6.0 | $929.23 | 326 | 0 | 151.6 | 6 | $905.64 |
| Weekly 125 every Monday | 95 / 100 | 0.56 | 7 | 91.7 | 13.0 | $1,186.84 | 273 | 0 | 106.0 | 13 | $1,161.64 |

## Table B: scenario tests (one 90-day run each)

| Scenario | Policy | Stockout days | Within limit (≤ 3) | Avg inventory | Orders | Total cost | Most stock held |
|---|---|---|---|---|---|---|---|
| Core | Winner (ROP 110, Q 50) | 0 | Yes | 48.5 | 32 | $2,094.64 | 120 |
| Core | Cheapest cost (ROP 100, Q 275) | 0 | Yes | 151.6 | 6 | $905.64 | 314 |
| Core | Weekly 125 every Monday | 0 | Yes | 106.0 | 13 | $1,161.64 | 196 |
| Promotion spike | Winner (ROP 110, Q 50) | 7 | No | 45.5 | 34 | $4,273.68 | 120 |
| Promotion spike | Cheapest cost (ROP 100, Q 275) | 2 | Yes | 141.0 | 7 | $1,935.64 | 322 |
| Promotion spike | Weekly 125 every Monday | 10 | No | 79.6 | 13 | $3,946.68 | 196 |
| High variability | Winner (ROP 110, Q 50) | 10 | No | 45.9 | 33 | $5,547.28 | 126 |
| High variability | Cheapest cost (ROP 100, Q 275) | 1 | Yes | 141.8 | 7 | $966.60 | 343 |
| High variability | Weekly 125 every Monday | 17 | No | 49.4 | 13 | $5,061.72 | 172 |
| Trend (+40%) | Winner (ROP 110, Q 50) | 2 | Yes | 36.7 | 37 | $2,694.16 | 120 |
| Trend (+40%) | Cheapest cost (ROP 100, Q 275) | 6 | No | 129.0 | 7 | $1,928.52 | 313 |
| Trend (+40%) | Weekly 125 every Monday | 12 | No | 62.1 | 13 | $4,675.52 | 181 |
| Variable lead times | Winner (ROP 110, Q 50) | 6 | No | 41.9 | 31 | $3,072.76 | 120 |
| Variable lead times | Cheapest cost (ROP 100, Q 275) | 5 | No | 130.1 | 6 | $2,106.40 | 307 |
| Variable lead times | Weekly 125 every Monday | 0 | Yes | 94.9 | 13 | $1,121.64 | 205 |

## Assumptions for these runs

- Weekly baseline: 125 units (the expected weekly demand, 14+13+14+16+20+26+22) ordered every Monday evening, no reorder point, arriving 5 days later.
- Variable lead times: core demand with the 30 lead times from `LeadTimes_Variable`, used in order; from order 31 the list starts again.
- Scenario sheets (Promo, HighVar, Trend) are single 90-day series from the course workbook, so each is one sample, not an average.
- No policy held more than 400 units in any run (storage limit).

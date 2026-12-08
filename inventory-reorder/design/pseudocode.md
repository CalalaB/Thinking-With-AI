# Pseudocode: Inventory Reorder Simulation

Written before any code (Step 2). Follows the decisions in `../framing-notes.md`.

Revised 8 Dec before coding: SIMULATE takes opening stock and lead time as inputs (defaults 120 and 5) and loops over however many days the demand list has, so tests can use short made-up demand lists. Revised again 8 Dec: inputs are checked before the simulation starts (see line 0). Algorithm 3 now uses MIN_PASSES = 90 instead of a rate, checks each policy's inputs, and breaks a full tie with the smaller Q.

## Constants (from the dataset's Parameters sheet)

```
OPENING_STOCK   = 120      default units on hand at the start of day 1, nothing on order
LEAD_TIME       = 5        default days from order to delivery
DAYS            = 90
MIN_ORDER       = 50       units
STORAGE_LIMIT   = 400      units
HOLDING_COST    = 0.04     $ per unit per day, on end-of-day stock
ORDER_COST      = 60       $ per order placed
LOST_SALE_COST  = 18       $ per unit of unmet demand
STOCKOUT_LIMIT  = 3        stockout days allowed in 90
EXTRA_RUNS      = 100      re-drawn demand samples
MIN_PASSES      = 90       extra runs (of 100) that must stay within STOCKOUT_LIMIT
WEEKDAY_MEANS   = Mon 14, Tue 13, Wed 14, Thu 16, Fri 20, Sat 26, Sun 22
```

## Algorithm 1: Simulate one policy over 90 days

```
FUNCTION SIMULATE(demand[1..n], ROP, Q, opening_stock = OPENING_STOCK, lead_time = LEAD_TIME)
 0: n ← number of days in demand                          ▹ 90 for the dataset; fewer in tests
    stop with an error if n = 0, or if any input is not a whole number in its allowed range:
    demand ≥ 0 each day, ROP ≥ 0, Q ≥ 1, opening_stock ≥ 0, lead_time ≥ 1
 1: on_hand ← opening_stock
 2: pipeline ← empty list of (arrival_day, quantity)
 3: stockout_days ← 0, lost_units ← 0, orders_placed ← 0, total_end_stock ← 0
 4: for day ← 1 to n do
 5:     for each order in pipeline do                         ▹ morning deliveries
 6:         if order.arrival_day = day then
 7:             on_hand ← on_hand + order.quantity
 8:             remove order from pipeline
 9:         end if
10:     end for
11:     sold ← minimum of (on_hand, demand[day])                ▹ lost sales: stock never below 0
12:     unmet ← demand[day] − sold
13:     if unmet > 0 then                                       ▹ demand exceeded available stock
14:         stockout_days ← stockout_days + 1
15:         lost_units ← lost_units + unmet
16:     end if
17:     on_hand ← on_hand − sold
18:     total_end_stock ← total_end_stock + on_hand             ▹ end-of-day stock
19:     position ← on_hand + sum of quantities in pipeline      ▹ inventory position
20:     if position ≤ ROP then                                  ▹ evening review: at most one order per evening
21:         add (day + lead_time, Q) to pipeline                ▹ counts even if it arrives after day n
22:         orders_placed ← orders_placed + 1
23:     end if
24: end for
25: avg_inventory ← total_end_stock / n
26: total_cost ← total_end_stock × HOLDING_COST
                 + orders_placed × ORDER_COST
                 + lost_units × LOST_SALE_COST
27: return stockout_days, avg_inventory, total_cost, orders_placed
END FUNCTION
```

## Algorithm 2: Generate one extra 90-day demand sample

```
FUNCTION GENERATE_DEMAND(seed)
1: set random generator to seed
2: for day ← 1 to DAYS do
3:     weekday ← weekday of day (day 1 = Monday)
4:     demand[day] ← random draw from Poisson(WEEKDAY_MEANS[weekday])
5: end for
6: return demand
END FUNCTION
```

## Algorithm 3: Search the grid and choose the best policy

```
 1: core_demand ← Demand column of the Demand_Core sheet
 2: samples ← GENERATE_DEMAND(seed) for seed ← 1 to EXTRA_RUNS   ▹ same 100 samples for every policy
 3: results ← empty list
 4: for ROP ← 40 to 200 in steps of 10 do
 5:     for Q ← MIN_ORDER to (STORAGE_LIMIT − ROP) in steps of 25 do   ▹ only policies with ROP + Q ≤ 400
            ▹ first stop with an error if Q < MIN_ORDER, ROP + Q > STORAGE_LIMIT,
            ▹ or any sample has a different number of days from core_demand
 6:         core ← SIMULATE(core_demand, ROP, Q)                        ▹ reported, does not decide
 7:         passes ← 0
 8:         for each sample in samples do
 9:             run ← SIMULATE(sample, ROP, Q)
10:             if run.stockout_days ≤ STOCKOUT_LIMIT then
11:                 passes ← passes + 1
12:             end if
13:         end for
14:         mean_inventory ← average of run.avg_inventory over the 100 runs
15:         mean_stockouts ← average of run.stockout_days over the 100 runs
16:         qualifies ← (passes ≥ MIN_PASSES)
17:         add (ROP, Q, core, mean_inventory, mean_stockouts, passes, qualifies) to results
18:     end for
19: end for
20: candidates ← results where qualifies is true
21: if candidates is empty then
22:     OUTPUT "No tested policy meets the stockout requirement"
23: else
24:     sort candidates by mean_inventory, then mean_stockouts, then ROP, then Q (all ascending)
25:     OUTPUT first candidate as the best policy
26: end if
27: OUTPUT the full results table, including every policy's core results and total cost
```

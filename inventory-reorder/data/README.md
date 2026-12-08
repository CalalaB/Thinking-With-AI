# Data

`SA3_Case3_InventoryDemand.xlsx` was **provided by the ENAI11-100 Thinking With AI teaching team on iLearn** for Skills Assignment 3, Case 3. I did not create or generate it, and it is unchanged from the copy on iLearn.

According to its own README sheet, the demand was generated synthetically in Python (NumPy, seed 33303): each day's demand is drawn from a Poisson distribution whose mean depends on the weekday (Mon 14, Tue 13, Wed 14, Thu 16, Fri 20, Sat 26, Sun 22).

Sheets used by this project:

| Sheet | Used for |
|---|---|
| `Parameters` | Opening stock, lead time, costs, storage limit, supplier minimum order |
| `Demand_Core` | The 90-day demand series (the `Demand` column only; `ExpectedDemand` is not known to the store in advance) |

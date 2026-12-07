# AI Collaboration Log

Skills Assignment 3, Case 3: Retail inventory reorder simulation.

Add a row each time AI is used in a meaningful way, on the day it happens. The last two columns are for your own judgement.

| Date | Tool used | Prompt (verbatim or summarised) | What you kept / changed / rejected | Why |
|---|---|---|---|---|
| 2026-12-07 | Claude | Asked whether the Assignment 3 task sheet was uploaded to the project; Claude located it and summarised what Case 3 requires (data, outputs, required order of work). | Kept the summary of Case 3's data, outputs and required order of work. I had already chosen Case 3 myself. | |
| 2026-12-07 | Claude | "set up the git repo and project folder so you're ready to commit from the first step" — Claude created the `inventory-reorder/` folder, this log, and the first commit in the Thinking-With-AI GitHub repo. | Kept the folder structure in my existing GitHub repo (I chose that over a local repo). | |
| 2026-12-07 | Claude | Claude reviewed my decomposition and flagged gaps: stockout definition, duplicate orders, lost sales, lead time, and when to measure inventory. | Kept all five points and answered them with my own decisions: stockout = any day demand exceeds stock, inventory position, lost sales, fixed lead time, end-of-day average. | Inventory position prevents repeat orders while a delivery is on its way. Lost sales avoid tracking backorders. A fixed lead time makes delivery scheduling predictable. |
| 2026-12-07 | Claude | Claude read the Surfside dataset and listed what in my framing to change or decide. | Kept the dataset's business rules (delivery on day d+5, opening stock 120, 50-unit minimum, use only the Demand column, several open orders). Changed lead time from 3 to 5 days. Rejected adding the workbook to the repo. | The rules come from the dataset. The workbook is iLearn course material I didn't create. |
| 2026-12-07 | Claude | Claude asked my decisions interactively and wrote them into `framing-notes.md`. | Chose to test only policies under the storage limit, count late orders as placed, and report total cost. | |
| 2026-12-07 | Claude | Claude confirmed my storage-limit condition ROP + Q ≤ 400. | The condition is my own; kept Claude's explanation of why it holds, which relies on my inventory-position rule. | |
| 2026-12-07 | Claude | Claude posed questions on naming the computational thinking pattern and gave feedback on my answers: policy search, the formula alternative (EOQ), and why time-stepped simulation misses nothing. | Changed my classification from simulation alone to simulation plus a brute-force search over a grid of policies. Added EOQ as a rejected alternative. Added that all events happen at day boundaries. | |
| 2026-12-07 | Claude | Claude asked how I'd choose the best policy and avoid overfitting, pointed out the brief doesn't set a stockout limit, and compared choosing the winner on the core data vs across 100 runs. | Changed my limit from 5 to 3 stockout days and set it as my own threshold. Chose the 90%-of-runs consistency test, to select across the 100 runs, tie-breaks and the no-winner rule. Kept total cost as reported only. | |
| 2026-12-07 | Claude | Claude wrote my pattern and policy-selection decisions into `framing-notes.md`. | Kept the sections in my own wording. | |

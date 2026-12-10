# Surfside Reorder Lab (interactive companion site)

Live version: https://claude.ai/artifact/RMmtRmbRyxbMLjpLvzeU3X

An interactive page built on this prototype's results:

- **Store**: scroll through the 90 core days for any policy, with a 3D glass bottle showing stock on hand; change the reorder point, order quantity and demand set.
- **Policy search**: re-runs all 167 policies over the 100 samples in the browser and checks every row against `results/results.csv`; a 3D policy landscape; the stockout-limit check from 0 to 5 days.
- **Back office**: the source and tests from this folder, a replay of the real `python -m pytest -v` output, and live checks against `results.csv`, `scenarios.csv`, `threshold_check.csv` and the Mini_Test trace.
- **Report story**: the report as a scrolling story.

The page re-implements `simulate()` and the search in JavaScript so it can run in a browser; it reproduces every figure in the results files exactly.

Files: `index.html` (the page), `data.json` (course demand data, the 100 samples from seeds 1-100, and the results CSVs), `code.json` (copies of this folder's source, tests and pytest output for the code viewer), `glass-font.json` (Archivo glyphs for the 3D lettering).

To run it locally, serve the folder (opening the file directly blocks the data files): `python -m http.server` inside `interactive-site/`, then open http://localhost:8000.

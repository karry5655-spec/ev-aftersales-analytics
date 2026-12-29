# Release verification · 交付验收

**2026-12-29 · Windows · Python 3.12.7 · MySQL Community Server 8.0.46 · Power BI Desktop 2.161.851.0**

| Status | Test | Observed evidence |
|---|---|---|
| PASS | Public download and snapshot integrity | Mesa count and page requests, NHTSA archives/dictionaries, NREL PDF obtained. [14 hashes](../data/manifest.csv) checked |
| PASS | End-to-end cached rebuild | run_pipeline.py --offline completed. Five facts and five dimensions, 11 FKs and three views. SQL ran against real MySQL |
| PASS | Quality and denominators | [51 checks](reconciliation.json) include order keys, matched site-month totals, issue bridge, rolling mean, MoM/YoY, 30/60/90-day eligibility and separate event IDs |
| PASS | Python tests | Six pytest tests passed. [Source](../tests) |
| PASS | SQL and notebooks | [32 CSV results](sql_results/README.md). Five notebooks ran with saved outputs in a Python kernel |
| PASS | Power BI file structure | 55 PBIP/PBIR JSON definitions passed Microsoft schema checks. Opened the project, applied changes, refreshed all imports and reopened from local cache |
| PASS | Power BI visuals | Four tabs rendered in Desktop, navigation, native hover and dropdowns present. Full-window captures in [screenshots](../powerbi/screenshots) |
| PASS | DAX execution | Queried all 36 measures [overall](dax_all.csv) and [December 2025](dax_dec2025.csv) using the local model. 94,046 orders and 4,757 ODI events agree with SQL. December issue value 560,588, MoM +31.19%, YoY −2.01%. Empty comparison contexts return blanks |
| PASS | PBIX local export | Desktop Save As created a PBIX with a DataModel, archive CRC test passed. Kept outside Git |
| PASS | Offline dashboard | Real Chrome at 1600×900 and 390×844. Four tabs, filters, reset, trace toggling, search, KPI values and page width checked. [Test script](../tests/check_browser.py) |
| PASS | Public project | [GitHub](https://github.com/karry5655-spec/ev-aftersales-analytics) returned both branches. The contributor API including anonymous identities listed only karry5655-spec. The Pages branch contains the dashboard directory only |
| PASS | README rendering | Both GitHub pages returned HTTP 200 in Chrome. Each rendered 13 images at nonzero dimensions, including the six badges, Plotly overview, four Desktop screenshots and two architecture diagrams |
| PASS | [GitHub Pages](https://karry5655-spec.github.io/ev-aftersales-analytics/) | Build succeeded. The same browser suite passed online at 1600×900 and 390×844. The desktop suite tested dates, site, make, model, model year, legend, reset, search and KPI changes. Mobile checks covered tab rendering and horizontal page overflow |
| PASS | Release review | [Tracked-file checks](../tests/release_check.py) found no blocked file type, sensitive pattern or missing local Markdown link. Raw inputs, database credentials and Power BI caches were excluded |
| FIXED | Issues found while running | Switched from incomplete model lookups to NHTSA bulk, escaped MySQL system column, explicitly selected SQLAlchemy schema, corrected waterfall axis type and delayed legend assertion |
| UNVERIFIED | Wider portability | No second PC, scheduled Power BI Service refresh, exhaustive filter permutations or independent business review. Desktop screenshot set is the local build |
| UNAVAILABLE | Actual invoice cost, repeat failure, owner return, exposure rates | Input fields insufficient. [Substitutes](../docs/KPI_Dictionary.md) |

To repeat the online check from the repository root, run

~~~powershell
python tests/check_browser.py https://karry5655-spec.github.io/ev-aftersales-analytics/
~~~

The release does not distribute private caches or a raw snapshot. External portals can revise historical data. A fresh fetch is not guaranteed to produce an identical checksum.

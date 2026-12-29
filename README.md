# EV After-Sales Service & Cost Analytics

[English](README.md)  ·  [简体中文](README_CN.md)  ·  [Live interactive dashboard](https://karry5655-spec.github.io/ev-aftersales-analytics/)

A data-driven analysis of fleet service operations, inventory costs, repeat work and battery-electric vehicle safety reports.

![Python](https://img.shields.io/badge/Python-3.12-263238?style=flat) ![Pandas](https://img.shields.io/badge/Pandas-2.2-007F7B?style=flat) ![MySQL](https://img.shields.io/badge/MySQL-8.0-263238?style=flat) ![SQL](https://img.shields.io/badge/SQL-32-007F7B?style=flat) ![Power BI](https://img.shields.io/badge/Power%20BI-36%20DAX-263238?style=flat) ![Plotly](https://img.shields.io/badge/Plotly-offline-007F7B?style=flat)

**2025 parts issue value fell 7.29%, yet special-order dollars grew 19.21%.** Start with the quantity bridge and the shop split. [Q10](reports/sql_results/Q10.csv) · [Q12](reports/sql_results/Q12.csv) · [Report](reports/Business_Analysis_Report.md)

![Plotly Dashboard · Service performance](assets/dashboard_preview/01.png)

## Overview and business questions

An independent public-data portfolio for an EV service analytics role. Which sites handle the workload? How much of the spending change reflects quantity? How concentrated are repeat openings? Which product reports merit review? The three populations below remain separate. No NIO internal data, affiliation or measured financial return.

## Live interactive dashboard

**[Explore all four pages](https://karry5655-spec.github.io/ev-aftersales-analytics/)** · For offline use, download the repository and open [dashboard/index.html](dashboard/index.html). Filter by month, shop or product, toggle series and search flagged groups. The bundled page contains aggregates only.

## Power BI Desktop · dashboard preview

| 01 · Operations | 02 · Costs |
|---|---|
|![Power BI 01](powerbi/screenshots/01.jpg)|![Power BI 02](powerbi/screenshots/02.jpg)|
| 03 · Service behavior | 04 · Product signals |
|![Power BI 03](powerbi/screenshots/03.jpg)|![Power BI 04](powerbi/screenshots/04.jpg)|

The opening image is Plotly. More web views · [02](assets/dashboard_preview/02.png) · [03](assets/dashboard_preview/03.png) · [04](assets/dashboard_preview/04.png)

## Data sources, coverage and cleaning

| Source | Grain | Evidence |
|---|---|---|
|[Mesa](https://citydata.mesaaz.gov/d/dxp5-uzjy) · 2022–25|Mixed vehicle / equipment orders|115,702 → 94,046 REPAIR|
|[Mesa inventory](https://citydata.mesaaz.gov/d/kcmk-yah6) · 2022–25|Shop-month|2 × 48 = 96|
|[NHTSA](https://www.nhtsa.gov/nhtsa-datasets-and-apis) · 2022–25|6 BEV models, receipt and model years|4,757 complaints · 60 campaigns|
|[NREL 80022](https://www.osti.gov/biblio/1799885) · 2020|Depot × bus fleet|3 BEB + 2 CNG|

Excluded 21,651 preventive and five open orders. Retained 20,409 zero-minute orders for sensitivity analysis. Validated all 96 shop-month reconciliations and 11 foreign keys. Distinct event counts prevent repeated components from inflating totals.

[Sources & rights](docs/Data_Sources.md) · [Manifest](data/manifest.csv) · [QA](reports/Data_Quality_Report.md) · [Dictionary](docs/Data_Dictionary.md)

![Pipeline](assets/architecture/pipeline.png)

## Database architecture and Power BI model

Five dimensions and five facts. Aggregate both Mesa facts to shop-month before joining. Ten Power Query imports feed a four-page PBIR report with 36 measures. The PBIP was opened and refreshed in Desktop. The cached PBIX stays local to protect operational details.

[PBIP](powerbi/EV_Aftersales_Dashboard.pbip) · [Model](powerbi/data_model.md) · [DAX](powerbi/dax_measures.dax) · [Engine output](reports/dax_all.csv)

![MySQL ER](assets/architecture/er.png)

## KPI framework and findings

| Metric | Result | Decision |
|---|---:|---|
|[Mean elapsed time](reports/sql_results/Q04.csv)|3.56 d|Audit zeroes and long tails|
|[Parts issued](reports/sql_results/Q09.csv)|$26,726,398|Inventory flow, no invoice attribution|
|[Units with repeat orders](reports/sql_results/Q16.csv)|2,128 / 2,255|Check parallel jobs|
|[Next order in 30 days](reports/sql_results/Q18.csv)|77.43%|Observe 92,337 eligible orders|
|[Forward collision avoidance](reports/sql_results/Q23.csv)|1,866|Triage reported issues|
|[BEB standardized labor share](reports/sql_results/Q14.csv)|64.83%|2020 only, $50/hour|

**Recommendations.** Review recurring special orders at East Mesa. Separate overlapping orders from repeat failures. Seek mileage, age and vehicle exposure before comparing products. [KPI](docs/KPI_Dictionary.md) · [Method](docs/Methodology.md) · [Summary](reports/Executive_Summary.md)

## SQL analysis

[32 MySQL results](reports/sql_results/README.md) · [SQL](sql) · [Pandas checks](src/validate_data.py)

~~~sql
WITH limits AS (SELECT 30 h UNION ALL SELECT 60 UNION ALL SELECT 90)
SELECT h,COUNT(*) eligible, SUM(IF(next_days<=h,1,0)) hits,AVG(IF(next_days<=h,1,0)) next_rate
FROM fact_service_orders CROSS JOIN limits WHERE day<=DATE_SUB('2025-12-31',INTERVAL h DAY) GROUP BY h ORDER BY h;
~~~

## Structure and reproduction

[src](src) · [sql](sql) · [notebooks](notebooks) · [powerbi](powerbi) · [dashboard](dashboard) · [charts](assets/charts) · [reports](reports) · [tests](tests)

Use Python 3.12 and a dedicated MySQL 8.0 schema. Configure local credentials in .env from .env.example. The import replaces the ten project tables’ rows.

~~~bash
python -m pip install -r requirements.txt
python run_pipeline.py
~~~

[Reproduction guide](docs/Reproduction_Guide.md) · [Test status](reports/Verification.md)

## Limitations and author

No transaction-level repair fees, comparable exposure, customer IDs or common diagnosis keys. No order-cost, owner-retention, failure-rate or confirmed repeat-repair estimate. [Limitations](docs/Limitations.md)

**[Yufan Ruan (Ryan)](https://github.com/karry5655-spec)** · [MIT](LICENSE) · [Data terms](docs/Data_Sources.md)

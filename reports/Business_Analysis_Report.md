# EV After-Sales Service & Cost Analytics
## Public fleet operations, battery bus costs and six BEV product signals

**Decision brief.** Lower inventory issue value masked higher special-order dollars in 2025. Investigate procurement mix separately from order throughput. Check parallel orders before setting a rework target. For product triage, review forward collision avoidance and electrical-system reports first.

### Research design and controls

The operational question is how a service team could monitor throughput, inventory exposure and follow-up work without a customer ledger. Mesa supplies openings and separate site-month inventory in 2022–2025. NHTSA supplies complaint and campaign receipts for six BEV models with both receipt year and model year in 2022–2025. Foothill Transit provides a distinct 2020 bus benchmark. No NIO data or commercial affiliation is implied.

The [audit](Data_Quality_Report.md) accounts for 115,702 order records, including 21,651 preventive and five open orders outside the corrective cohort. All 96 inventory groups reconcile to their parts streams. [Definitions](../docs/KPI_Dictionary.md) identify denominator and grain. Recommendations below have not been operationally tested.

### 1. Did lower workload improve turnaround?

**Metric and evidence.** For both Mesa sites, [Q07](sql_results/Q07.csv) groups completed corrective orders by opening year. From 2024 to 2025, volume fell from 25,027 to 22,649 (−9.50%), active equipment numbers rose from 1,863 to 1,968 and mean elapsed time moved from 3.91 to 3.93 days. Across all four years 20,409 orders had identical timestamps. Median elapsed time was 164 minutes.

**Interpretation and recommendation.** Lower volume coincided with broader asset coverage and little change in the mean. Audit zero-minute jobs by site and reason. Split queue, parts wait and active technician time before changing capacity.

### 2. What changed inventory dollars?

**Metric and evidence.** Using [Q10](sql_results/Q10.csv), factor issued value into quantity times blended unit value. Mesa issued $7,437,163 in 2024 and $6,894,796 in 2025, down $542,367. Quantity moved from 225,788 to 204,837. Holding the old unit value fixed gives −$690,098.69. The blended value shifted from $32.94 to $33.66, adding $147,731.69 at current quantity. [Q11](sql_results/Q11.csv) applies the same bridge monthly.

**Interpretation and recommendation.** Lower quantity outweighed higher blended value. Obtain SKU, return and vendor data before attributing the residual to price. Reprice a fixed basket to test that hypothesis.

### 3. Where should procurement investigate?

**Metric and evidence.** [Q10](sql_results/Q10.csv) shows special-order dollars rising 19.21% from $1,215,771 to $1,449,374 in 2024–2025. For 2022–2025, special orders accounted for 25.22% of EM issues and 13.86% of FS issues by value in [Q12](sql_results/Q12.csv). [Q29](sql_results/Q29.csv) flags FS in April 2024 at $535,423, 2.98 population standard deviations above its mean.

**Interpretation and recommendation.** Distinguish a sustained mix difference from a single spike. Check recurring special orders in EM and batch issues or late returns in FS. Neither establishes waste.

### 4. How concentrated is service use?

**Metric and evidence.** In 2022–2025, [2,128 of 2,255 units](sql_results/Q16.csv) appeared more than once. [Q19](sql_results/Q19.csv) assigns 61,111 of 94,046 orders (64.98%) to 286 units with 51 or more orders. Counting subsequent openings within 0–30 days among fully observable index orders gives 71,494/92,337 (77.43%). [Q18](sql_results/Q18.csv) gives 78,248/90,610 at 60 days and 80,759/88,712 at 90 days.

**Interpretation and recommendation.** [Q32](sql_results/Q32.csv) identifies 7,119 overlapping consecutive pairs. Review utilization, class and same-day splitting before judging rework. Require diagnosis and handover dates for a return-after-repair metric.

### 5. Which product signals warrant review?

**Metric and evidence.** In the 2022–2025 six-model BEV cohort [Q03](sql_results/Q03.csv) counts 4,757 distinct ODI reports and 60 campaigns. [Q23](sql_results/Q23.csv) counts an ODI number once per system. Forward collision avoidance (1,866) and electrical (1,278) represent 40.92% of report–system pairs. [Q24](sql_results/Q24.csv) identifies 1,239 adaptive cruise reports. [Q22](sql_results/Q22.csv) counts 2,051 Model Y reports.

**Interpretation and recommendation.** Review intervention, warning and power-loss contexts separately. Gather compatible vehicle exposure, mileage and software versions before assessing incidence. Raw counts cannot rank reliability.

### 6. How material is standardized labor?

**Metric and evidence.** [Q14](sql_results/Q14.csv) restricts the independent 2020 Foothill comparison to three BEB groups. The 593,504 miles incurred $111,386.16 in parts plus $205,317 in labor at the study’s common $50/hour. Labor represents 64.83% of $316,703.16. The mileage-weighted cost is $0.534 per mile.

**Interpretation and recommendation.** Scheduled work is included. Stratify by age, route, warranty and depot before comparing fleets. Do not impute passenger-vehicle prices or Mesa invoices from bus costs.

### Monitoring and next study

Monthly, reconcile keys and dollars before screening outliers and repeated work. Quarterly, review exposure definitions. A follow-up study needs authorized repair lines, tax, labor, part numbers, diagnosis, release timestamps and stable pseudonymous customer keys. Validate any triage rule against manually confirmed cases in a later holdout period. No cost reduction, commercial impact or service improvement has been measured.

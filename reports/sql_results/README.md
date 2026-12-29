# MySQL results

| Query | Decision | Rows |
|---|---|---:|
| [Q01](Q01.csv) | Check order uniqueness and calendar/site keys | 1 |
| [Q02](Q02.csv) | Reconcile source dollars to the two parts streams | 1 |
| [Q03](Q03.csv) | Count mentions separately from unique events | 2 |
| [Q04](Q04.csv) | Overall throughput and elapsed time | 1 |
| [Q05](Q05.csv) | Full calendar months, same-month prior year and rolling volume | 48 |
| [Q06](Q06.csv) | Compare capacity by shop without summing unique units across shops | 2 |
| [Q07](Q07.csv) | Annual throughput | 4 |
| [Q08](Q08.csv) | Identify reason codes carrying most workload | 11 |
| [Q09](Q09.csv) | Monthly issued value and growth over 48 complete months | 48 |
| [Q10](Q10.csv) | Annual bridge inputs | 4 |
| [Q11](Q11.csv) | Issued value effect of volume then blended unit value (includes mix) | 47 |
| [Q12](Q12.csv) | Flag shops with high special-order exposure | 2 |
| [Q13](Q13.csv) | Independent 2020 benchmark by depot and powertrain | 5 |
| [Q14](Q14.csv) | Mileage-weighted battery bus cost, standardized labor only | 1 |
| [Q15](Q15.csv) | Running annual issue value | 96 |
| [Q16](Q16.csv) | Repeated equipment numbers in the observed window | 1 |
| [Q17](Q17.csv) | Independent sequence reconstruction. Same-day gaps are zero | 1 |
| [Q18](Q18.csv) | Next order in 0..N days. Remove right-censored index orders independently | 3 |
| [Q19](Q19.csv) | Unit frequency distribution | 5 |
| [Q20](Q20.csv) | First observed vs subsequent orders | 48 |
| [Q21](Q21.csv) | Annual activity by first observed cohort | 10 |
| [Q22](Q22.csv) | Complaint volume by model, no exposure denominator | 6 |
| [Q23](Q23.csv) | Count each complaint once per `system`, then compute cumulative share | 35 |
| [Q24](Q24.csv) | Top 10 detailed complaint categories | 10 |
| [Q25](Q25.csv) | Distinct campaigns with multiple model years | 6 |
| [Q26](Q26.csv) | Calendar trend with independent event counts | 48 |
| [Q27](Q27.csv) | Most frequent systems within model-year | 71 |
| [Q28](Q28.csv) | Electrical-`system` complaints by model and receipt year | 23 |
| [Q29](Q29.csv) | Screening only: high site-month parts dollars (mean + 2 population SD) | 1 |
| [Q30](Q30.csv) | Shop-specific P99 elapsed time flags, public aggregate | 2 |
| [Q31](Q31.csv) | Long orders by month, shop and source reason | 243 |
| [Q32](Q32.csv) | Investigate overlap before treating subsequent orders as repeat failures | 1 |

# 口径 / Analytical design

## Eligibility and lineage

- 2022-01-01 through 2025-12-31 inclusive, local business dates. Exact equipment identifiers are read as strings and mapped to integer surrogate keys locally. They are used within the Mesa snapshot only. The crosswalk is excluded from Git. Closed corrective work orders are indexed by opening time. Preventive records are counted in the audit only.
- Use end minus start in minutes, not the supplied rounded days. Unknown duration is null. Negative durations are copied to a local exceptions file and excluded from time means. An unusually long valid order stays in volume and time metrics.
- Apply an exact manufacturer and model allow-list for Tesla Model 3 and Model Y, Hyundai IONIQ 5, Kia EV6, Ford Mustang Mach-E and Nissan Leaf. Normalize only the explicit Ford spelling MUSTANG MACH E. Exclude IONIQ 5 N. Require product type V, model year 2022–25 and receipt 2022–25. This is a purposive sample. A model year can be received earlier or later than its numeric year.
- Complaint LDATE and recall RCDATE are dates received by NHTSA. Count ODINO and CAMPNO separately and distinctly. A campaign can cover many models. System comes from the first colon-delimited label. Count distinct ODI within each system and use the sum of those counts as the Pareto denominator. Do not infer battery, motor or controller causes from broad electrical labels.

## 分母和观察窗

单设备按开单时点、代理工单键升序排列。统计期内至少两单的设备除以全部有单设备，跨站去重。页面上的首次观察是源窗口内首次，不能代表车辆生命周期第一次。分组热力图用全站首见年与所选站点整年活跃，月筛选仅决定展示哪些年度列。

第 h 天观察指标以符合资格的索引工单为分母，要求开单日不晚于 2025-12-31 减 h 天。下次同设备开单日期差在 [0,h] 内即命中。统计截止后未观察到的索引单不进入分母。无下一单但随访充分时计为未命中。站点和月份只筛索引单，追踪跨站下一单直至数据截止。开单日差可为零。既无同因诊断，也不能确认上一次已交车，不计算复修率。

## Cost bridge

Inventory uses nominal USD and issued quantities. For two complete periods define Q as quantity, V as issued value, U = V/Q. Use a sequential bridge.

- Quantity effect = (Q1 − Q0) × U0.
- Unit value and mix = Q1 × (U1 − U0).
- The effects sum to V1 − V0. Multiplication order assigns the interaction to mix. Both quantities must be positive. Product-level prices are unavailable. The web chart compares endpoints. Q11 compares adjacent months. The reports compare calendar years.
- A true order bridge would require order-level actuals and distinct orders with non-null cost. Inventory is not that numerator. Bus costs include scheduled maintenance. Use NREL C.2 and E.2 USD, excluding CNG when quoting a battery-electric-only statistic. Never pool Mesa USD and NREL USD.
- All growth measures use complete contiguous calendar periods and return blank for undefined comparisons. For arbitrary skipped dates, first rebuild the calendar index. A rising cost alone carries no positive or negative business judgment.

## QA

Stage checks use [Pandas](../src/validate_data.py), [SQL](../sql/03_data_quality.sql) and [DAX samples](../reports/dax_dec2025.csv). Monthly units are non-additive. High expense screening is only available at site-month grain. Annual thresholds are not re-estimated on a filtered month. Source snapshots may be revised, so compare the manifest before using point estimates.

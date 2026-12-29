# KPI dictionary · 指标定义
[完整 DAX](../powerbi/dax_measures.dax) · [SQL 文件](../sql) · [执行输出](../reports/sql_results/README.md)。SQL 列指向对应基表或直接计算，窗口派生公式列明如下。空分母或缺少基期返回空值。金额均为名义美元。
| 中文 / English | 定义与限制 | 来源及粒度 | SQL | DAX 表达式 |
|---|---|---|---|---|
|维修订单量 / Total Service Orders|仅纳入已关闭 REPAIR 工单|Mesa 设备/工单|[Q04](../reports/sql_results/Q04.csv)|`DISTINCTCOUNT(fact_service_orders[order_key])`|
|车辆及设备数 / Unique Units|去重车辆及设备编号，可能含拖车|Mesa 设备/工单|[Q04](../reports/sql_results/Q04.csv)|`DISTINCTCOUNT(fact_service_orders[unit_key])`|
|重复服务设备 / Repeat Service Units|所选期内至少两张工单的设备数|Mesa 设备/工单|[Q16](../reports/sql_results/Q16.csv)|`COUNTROWS(FILTER(VALUES(fact_service_orders[unit_key]), [Total Service Orders] > 1)) + 0`|
|重复服务占比 / Repeat Service Rate|设备重复服务占比，不能解释为车主留存|Mesa 设备/工单|[Q16](../reports/sql_results/Q16.csv)|`DIVIDE([Repeat Service Units],[Unique Units])`|
|平均维修历时 / Average Repair Duration|开单至结束的自然日，包含等待|Mesa 设备/工单|[Q04](../reports/sql_results/Q04.csv)|`AVERAGE(fact_service_orders[minutes])/1440`|
|平均开单间隔 / Average Service Interval|相邻开单日期间隔，前单可在所选期之前|Mesa 设备/工单|[Q17](../reports/sql_results/Q17.csv)|`AVERAGE(fact_service_orders[gap_days])`|
|超长工单数 / Long Orders|超过所属站点全期 P99 的工单|Mesa 设备/工单|[Q30](../reports/sql_results/Q30.csv)|`SUM(fact_service_orders[long_flag])`|
|延迟标记占比 / Delay Rate|带延迟标记的工单占比|Mesa 设备/工单|[Q06](../reports/sql_results/Q06.csv)|`DIVIDE(SUM(fact_service_orders[has_delay]),[Total Service Orders])`|
|配件出库额 / Issued Value|梅萨配件出库金额，美元，独立于工单|Mesa 站点月|[Q09](../reports/sql_results/Q09.csv)|`SUM(fact_issues[total_issue_value])`|
|常备件金额 / Stock Value|常备件出库金额|Mesa 站点月|[Q09](../reports/sql_results/Q09.csv)|`SUM(fact_issues[stock_issue_value])`|
|专项件金额 / Special Value|专项订购件出库金额|Mesa 站点月|[Q09](../reports/sql_results/Q09.csv)|`SUM(fact_issues[special_order_issue_value])`|
|出库数量 / Issued Quantity|配件出库数量|Mesa 站点月|[Q09](../reports/sql_results/Q09.csv)|`SUM(fact_issues[total_issue_quantity])`|
|专项件占比 / Special Share|专项订购件出库金额占比|Mesa 站点月|[Q12](../reports/sql_results/Q12.csv)|`DIVIDE([Special Value],[Issued Value])`|
|上月出库额 / Previous Month Issued|单月上下文的上月出库额|Mesa 站点月|[Q09](../reports/sql_results/Q09.csv)|`IF(HASONEVALUE(dim_date[mo]),CALCULATE([Issued Value],DATEADD(dim_date[day],-1,MONTH)))`|
|上年同月出库额 / Previous Year Issued|单月上下文的去年同期出库额|Mesa 站点月|[Q09](../reports/sql_results/Q09.csv)|`IF(HASONEVALUE(dim_date[mo]),CALCULATE([Issued Value],SAMEPERIODLASTYEAR(dim_date[day])))`|
|出库额环比 / Monthly Issue Growth|出库额环比|Mesa 站点月|[Q09](../reports/sql_results/Q09.csv)|`DIVIDE([Issued Value]-[Previous Month Issued],[Previous Month Issued])`|
|出库额同比 / Yearly Issue Growth|出库额同比|Mesa 站点月|[Q09](../reports/sql_results/Q09.csv)|`DIVIDE([Issued Value]-[Previous Year Issued],[Previous Year Issued])`|
|订单环比 / Monthly Order Growth|月度开单量环比|Mesa 设备/工单|[Q05](../reports/sql_results/Q05.csv)|`VAR P = IF(HASONEVALUE(dim_date[mo]),CALCULATE([Total Service Orders],DATEADD(dim_date[day],-1,MONTH))) RETURN DIVIDE([Total Service Orders]-P,P)`|
|年内累计订单 / Order YTD|本年累计维修单|Mesa 设备/工单|[Q05](../reports/sql_results/Q05.csv)|`TOTALYTD([Total Service Orders],dim_date[day])`|
|年内累计出库额 / Issued YTD|本年累计出库额|Mesa 站点月|[Q15](../reports/sql_results/Q15.csv)|`TOTALYTD([Issued Value],dim_date[day])`|
|站点贡献 / Issue Contribution|所选站点内金额贡献|Mesa 站点月|[Q12](../reports/sql_results/Q12.csv)|`DIVIDE([Issued Value],CALCULATE([Issued Value],ALLSELECTED(dim_site)))`|
|滚动三月出库额 / Rolling 3M Issued|三个完整月出库金额均值|Mesa 站点月|[Q09](../reports/sql_results/Q09.csv)|`VAR T = DATESINPERIOD(dim_date[day], MAX(dim_date[day]), -3, MONTH) VAR M = CALCULATE(DISTINCTCOUNT(dim_date[mo]),REMOVEFILTERS(dim_date),T) RETURN IF(M=3 && HASONEVALUE(dim_date[mo]), CALCULATE([Issued Value],REMOVEFILTERS(dim_date),T)/3)`|
|公交配件费 / Total Parts Cost|2020 公交配件成本，含维护|NREL 场站车队|[Q13](../reports/sql_results/Q13.csv)|`SUM(fact_bus_cost[parts_usd])`|
|公交标准人工费 / Total Labor Cost|公交人工，报告按每小时 50 美元标准化|NREL 场站车队|[Q13](../reports/sql_results/Q13.csv)|`SUM(fact_bus_cost[labor_usd])`|
|公交标准维保费 / Standard Maintenance|公交标准化维保费用，含计划保养|NREL 场站车队|[Q13](../reports/sql_results/Q13.csv)|`SUM(fact_bus_cost[standard_usd])`|
|公交配件占比 / Parts Cost Percentage|同口径公交配件占比|NREL 场站车队|[Q13](../reports/sql_results/Q13.csv)|`DIVIDE([Total Parts Cost],[Standard Maintenance])`|
|公交人工占比 / Labor Cost Percentage|同口径公交人工占比|NREL 场站车队|[Q13](../reports/sql_results/Q13.csv)|`DIVIDE([Total Labor Cost],[Standard Maintenance])`|
|单位里程维保费 / USD per Mile|按里程加权的标准化维保成本|NREL 场站车队|[Q13](../reports/sql_results/Q13.csv)|`DIVIDE([Standard Maintenance],SUM(fact_bus_cost[miles]))`|
|投诉量 / Complaints|去重 ODI 编号|NHTSA 产品事件|[Q03](../reports/sql_results/Q03.csv)|`DISTINCTCOUNT(fact_complaints[event_id])`|
|召回活动数 / Recall Campaigns|去重召回活动编号|NHTSA 产品事件|[Q03](../reports/sql_results/Q03.csv)|`DISTINCTCOUNT(fact_recalls[event_id])`|
|投诉车型数 / Reported Models|投诉涉及的车型|NHTSA 产品事件|[Q22](../reports/sql_results/Q22.csv)|`COUNTROWS(SUMMARIZE(fact_complaints,dim_model[model]))`|
|投诉涉及系统数 / Reported Systems|投诉涉及的系统数|NHTSA 产品事件|[Q23](../reports/sql_results/Q23.csv)|`COUNTROWS(SUMMARIZE(fact_complaints,dim_component[system]))`|
|车型报告量排序 / Model Volume Rank|按报告量排序，不能衡量可靠性|NHTSA 产品事件|[Q22](../reports/sql_results/Q22.csv)|`RANKX(ALLSELECTED(dim_model[model]),[Complaints],,DESC,Dense)`|
|30天内再开单 / Next 30 Days|窗口充分的开单中 30 天内同设备再开单占比，含同日|Mesa 设备/工单|[Q18](../reports/sql_results/Q18.csv)|`VAR E = FILTER(fact_service_orders, fact_service_orders[day] <= DATE(2025,12,31)-30) RETURN DIVIDE(SUMX(E,IF(NOT ISBLANK(fact_service_orders[next_days]) && fact_service_orders[next_days]<=30,1,0)),COUNTROWS(E))`|
|60天内再开单 / Next 60 Days|窗口充分的开单中 60 天内同设备再开单占比，含同日|Mesa 设备/工单|[Q18](../reports/sql_results/Q18.csv)|`VAR E = FILTER(fact_service_orders, fact_service_orders[day] <= DATE(2025,12,31)-60) RETURN DIVIDE(SUMX(E,IF(NOT ISBLANK(fact_service_orders[next_days]) && fact_service_orders[next_days]<=60,1,0)),COUNTROWS(E))`|
|90天内再开单 / Next 90 Days|窗口充分的开单中 90 天内同设备再开单占比，含同日|Mesa 设备/工单|[Q18](../reports/sql_results/Q18.csv)|`VAR E = FILTER(fact_service_orders, fact_service_orders[day] <= DATE(2025,12,31)-90) RETURN DIVIDE(SUMX(E,IF(NOT ISBLANK(fact_service_orders[next_days]) && fact_service_orders[next_days]<=90,1,0)),COUNTROWS(E))`|

## 不可得指标
| 指标 | 定义 / 缺口 | 状态 | 可行替代 |
|---|---|---|---|
|总维修成本 / Total Repair Cost|有效单实际金额之和，缺工单费用|Unavailable — insufficient source data|独立出库额 Q09|
|单均维修成本 / Average Repair Cost|实际金额除以有金额的唯一单数，缺发票|Unavailable — insufficient source data|每件出库均值 Q10|
|30 天复修率 / Repeat Repair Rate|需要同诊断、上次完工及足够随访，缺同因标识|Unavailable — insufficient source data|再次开单 Q18|
|返店率与留存 / Customer Return & Retention|需要稳定车主和首访队列|Unavailable — insufficient source data|设备群组 Q21|
|故障率 / Failure Rate|缺同辖区暴露量和确诊事件|Unavailable — insufficient source data|报告量 Q22|
|单笔高价订单 / High-Cost Orders|无单笔金额|Unavailable — insufficient source data|站点月金额 Q29|
|订单量价归因 / Repair Cost Drivers|无单笔实收或实付金额|Unavailable — insufficient source data|出库量与混合均值 Q11|

工单分项占比及其环比、同比、累计与排名同样为 Unavailable — insufficient source data。出库变化按 Q11 先数量后均值分解。站点月高金额按全期站点均值加两倍总体标准差筛查。Q13 为公交组数据，人工按每小时 50 美元标准化。
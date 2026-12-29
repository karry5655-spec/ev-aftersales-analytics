# 新能源汽车售后服务与成本分析看板

[English](README.md)  ·  [简体中文](README_CN.md)  ·  [在线交互看板](https://karry5655-spec.github.io/ev-aftersales-analytics/)

从维修工单、配件出库和车辆重复开单出发，结合六款纯电车型投诉与召回，分析售后团队需要优先核查的问题。

![Python](https://img.shields.io/badge/Python-3.12-263238?style=flat) ![Pandas](https://img.shields.io/badge/Pandas-2.2-007F7B?style=flat) ![MySQL](https://img.shields.io/badge/MySQL-8.0-263238?style=flat) ![SQL](https://img.shields.io/badge/SQL-32-007F7B?style=flat) ![Power BI](https://img.shields.io/badge/Power%20BI-36%20DAX-263238?style=flat) ![Plotly](https://img.shields.io/badge/Plotly-offline-007F7B?style=flat)

**2025 年配件出库额下降 7.29%，专项订购件金额却增长 19.21%。** 从数量与混合均值拆解入手，再看两个站点的结构差异。 [Q10](reports/sql_results/Q10.csv) · [Q12](reports/sql_results/Q12.csv) · [完整报告](reports/Business_Analysis_Report_CN.md)

![Plotly Dashboard · Service performance](assets/dashboard_preview/01.png)

## 项目背景与业务问题

面向新能源汽车售后数据分析岗位的独立项目。运营看站点负荷与周转，采购看出库金额变化，产品团队看纯电投诉集中在哪些系统。三个样本分别分析，未使用蔚来内部数据，也没有企业合作或实测收益。

## 在线交互看板

**[直接打开四页看板](https://karry5655-spec.github.io/ev-aftersales-analytics/)** · 离线使用请下载完整仓库并打开 [dashboard/index.html](dashboard/index.html)。支持月份、站点、品牌、车型及车型年筛选，点击图例切换序列，搜索异常汇总。网页仅含汇总数据。

## Power BI Desktop · 实际运行截图

| 01 · 维修经营 | 02 · 配件与成本 |
|---|---|
|![Power BI 01](powerbi/screenshots/01.jpg)|![Power BI 02](powerbi/screenshots/02.jpg)|
| 03 · 设备行为 | 04 · 纯电产品 |
|![Power BI 03](powerbi/screenshots/03.jpg)|![Power BI 04](powerbi/screenshots/04.jpg)|

首图为 Plotly。其他网页视图 · [02](assets/dashboard_preview/02.png) · [03](assets/dashboard_preview/03.png) · [04](assets/dashboard_preview/04.png)

## 数据来源、规模与清洗

| 来源 | 粒度 | 入选范围 |
|---|---|---|
|[Mesa](https://citydata.mesaaz.gov/d/dxp5-uzjy) · 2022–25|混合车队车辆及设备工单|115,702 → 94,046 REPAIR|
|[Mesa inventory](https://citydata.mesaaz.gov/d/kcmk-yah6) · 2022–25|站点月|2 × 48 = 96|
|[NHTSA](https://www.nhtsa.gov/nhtsa-datasets-and-apis) · 2022–25|六款纯电车型，接收年与车型年双限|4,757 件投诉 · 60 项召回|
|[NREL 80022](https://www.osti.gov/biblio/1799885) · 2020|公交场站 × 车队|3 BEB + 2 CNG|

剔除 21,651 条计划保养及 5 条未闭单，保留 20,409 条零分钟记录做敏感性分析。逐项核对 96 个站点月及 11 条外键。按独立编号统计投诉和召回，避免部件展开重复计数。

[Sources & rights](docs/Data_Sources.md) · [Manifest](data/manifest.csv) · [QA](reports/Data_Quality_Report.md) · [Dictionary](docs/Data_Dictionary.md)

![Pipeline](assets/architecture/pipeline.png)

## 数据库架构与 Power BI 模型

五张维表、五张事实表。工单与出库先按站点月聚合再关联。十个 Power Query 导入查询、36 个度量和四页 PBIR 报表均已在 Desktop 加载。含明细缓存的 PBIX 仅在本机保留。

[PBIP](powerbi/EV_Aftersales_Dashboard.pbip) · [Model](powerbi/data_model.md) · [DAX](powerbi/dax_measures.dax) · [Engine output](reports/dax_all.csv)

![MySQL ER](assets/architecture/er.png)

## 指标体系与业务发现

| 指标 | 结果 | 业务解读 |
|---|---:|---|
|[平均工单历时](reports/sql_results/Q04.csv)|3.56 d|先核对零时长和长尾|
|[配件出库](reports/sql_results/Q09.csv)|$26,726,398|库存业务，无法分摊到工单|
|[设备重复开单](reports/sql_results/Q16.csv)|2,128 / 2,255|优先检查并行单|
|[30 天内再开单](reports/sql_results/Q18.csv)|77.43%|分母 92,337 张，非同因复修|
|[前向碰撞预防](reports/sql_results/Q23.csv)|1,866|优先复核报告场景|
|[纯电公交标准人工占比](reports/sql_results/Q14.csv)|64.83%|独立 2020 年样本，50 美元/小时|

**建议**　先复核东区专项件是否反复采购，识别并行单，再补充里程、车龄和保有量开展产品比较。 [KPI](docs/KPI_Dictionary.md) · [Method](docs/Methodology.md) · [Summary](reports/Executive_Summary.md)

## SQL 分析

[32 MySQL results](reports/sql_results/README.md) · [SQL](sql) · [Pandas checks](src/validate_data.py)

~~~sql
WITH limits AS (SELECT 30 h UNION ALL SELECT 60 UNION ALL SELECT 90)
SELECT h,COUNT(*) eligible, SUM(IF(next_days<=h,1,0)) hits,AVG(IF(next_days<=h,1,0)) next_rate
FROM fact_service_orders CROSS JOIN limits WHERE day<=DATE_SUB('2025-12-31',INTERVAL h DAY) GROUP BY h ORDER BY h;
~~~

## 项目结构与复现

[src](src) · [sql](sql) · [notebooks](notebooks) · [powerbi](powerbi) · [dashboard](dashboard) · [charts](assets/charts) · [reports](reports) · [tests](tests)

使用 Python 3.12 和独立 MySQL 8.0 库。按 .env.example 配置本地 .env，导入会替换项目十张表的数据。

~~~bash
python -m pip install -r requirements.txt
python run_pipeline.py
~~~

[Reproduction guide](docs/Reproduction_Guide.md) · [Test status](reports/Verification.md)

## 数据局限与作者

缺少逐单实际费用、可比暴露量、稳定车主标识及同因诊断，无法计算单均维修费、车主留存、故障率及真实复修率。 [Limitations](docs/Limitations.md)

**[Yufan Ruan (Ryan)](https://github.com/karry5655-spec)** · [MIT](LICENSE) · [Data terms](docs/Data_Sources.md)

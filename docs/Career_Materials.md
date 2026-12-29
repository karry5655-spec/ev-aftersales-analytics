# 新能源汽车售后服务与成本分析看板

**独立公开数据项目 · Yufan Ruan (Ryan)**  
MySQL 8.0 · SQL · Python · Pandas · Power BI Desktop · Power Query · DAX · Plotly

## 中文简历

- 接入美国市政车队、交通安全监管及国家实验室公开数据，用 Pandas 清洗 11.57 万条工单记录，分离保养与未闭单，保留 94,046 张维修单。
- 设计 MySQL 多事实表模型与 11 条外键，编写 32 条质量及业务查询，使用窗口函数核算维修间隔、同比环比并拆解配件出库金额变化。
- 使用 Power Query 导入十张表，编写 36 个 DAX 度量值，在 Power BI Desktop 开发并刷新四页交互看板，配套离线网页及跨工具核验。
- 发现车队配件出库额同比下降 7.29% 时专项件金额增长 19.21%，建议核查采购结构，并从 4,757 件纯电车型投诉中识别优先复核系统。

## English résumé

**EV After-Sales Service & Cost Analytics Dashboard | Independent portfolio project**

- Processed 115,702 municipal fleet records with Pandas, isolating 94,046 closed corrective orders and separating preventive work from repairs.
- Built a 10-table MySQL warehouse with 11 foreign keys and 32 SQL analyses and controls covering service intervals, growth and inventory value drivers.
- Developed and refreshed four Power BI pages with 36 DAX measures and 10 Power Query imports. Built and browser-tested an offline Plotly companion.
- Identified 19.21% growth in special-order issues despite a 7.29% decline in total issue value and analyzed 4,757 distinct complaints for six BEV models.

## GitHub description

Four-page Power BI and Plotly portfolio analyzing public fleet repairs, parts issues, electric bus costs and BEV safety reports with MySQL and Pandas.

## BOSS 直聘

独立完成公开数据售后分析项目，覆盖 2022–2025 年市政混合车队维修、配件出库及六款纯电车型投诉与召回，另用 2020 年电动公交数据分析标准化维保成本。以 Python、MySQL 和 Power BI 完成清洗建模、32 条分析及检查查询、36 个度量值和四页看板。发现专项件金额与总出库额走势相反，提出分站点核查采购结构的建议。提供实际可访问的交互页面及中英文报告。

## 60 秒介绍

我做这个项目时，先解决了公开资料能回答什么的问题。梅萨市有真实工单和配件库存，但没有逐单金额。我把 11.57 万条记录清洗成 94,046 张维修单，并把库存独立建表。分析发现，2025 年总出库额下降 7.29%，但专项订购件增长了 19.21%。我继续拆出数量和均值的影响，建议先看东区专项采购是否有重复需求。新能源部分，我对六款纯电车型的投诉按编号去重，识别出前向碰撞预防和电气系统两类重点线索。整个项目用了 MySQL、Pandas 和 Power BI，四页看板可以实际操作。我也保留了数据边界，例如没有车主标识就不计算返店率。

## 3 分钟深度介绍

我想回答售后团队三个实际问题。第一，工单量和周转在怎样变化。第二，配件金额为什么变化。第三，产品问题应该先调查什么。公开渠道没有同时覆盖工单、车主和实际费用的新能源明细，所以我按证据分别设计了模型。

我从梅萨市政府门户下载了 2022 到 2025 年的工单，排除 21,651 条计划保养和 5 条未关闭维修，得到 94,046 张关闭维修单。这个样本存在两个容易忽略的细节。首先设备编号可能包含拖车，所以看板称为车辆及设备。其次两万多张工单起止时间相同。我保留这些记录，同时给出敏感性分析。平均历时是 3.56 天，中位数只有 164 分钟，直接拿均值设技师考核目标会有问题。

数据工程上，我用 Pandas 显式解析日期和类型，通过多对一约束验证维度。MySQL 建了十张表、十一条外键。我用 LAG 和 LEAD 计算前后单时间间隔，发现 7,119 对相邻工单时间重叠。因此 30 天再开单比例虽然达到 77.43%，也不能当作维修质量差的证据。需要再取得交车与故障代码，确认同车同因。

配件表只有站点月汇总，我先把工单也聚合到相同粒度，核对关联前后的金额和订单总量。2025 年比 2024 年少出库约 54 万美元。我用基期每件均值计算数量影响，下降约 69 万美元，均值与结构变化又增加约 15 万美元。专项件金额逆势增长，所以我建议先按料号和站点拆解。另用国家实验室公布的三组纯电公交作参照，把统一费率人工与实际配件分开披露。

产品部分采用 NHTSA 六款纯电车型样本，按投诉号和召回活动号分别去重。前向碰撞预防与电气系统占投诉和系统组合的 40.92%，适合作为产品复核入口。没有车辆暴露量，我不会给出可靠性排名。

最后用 Power Query 加载表，写了 36 个 DAX 度量值，通过本机分析引擎查询和 SQL 复算验证结果。Power BI 服务于深入分析，公开网页方便招聘方直接筛选。若能在真实售后团队继续推进，我会优先核实拆单规则、故障诊断和价格构成，再用后续月份验证建议。

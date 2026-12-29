# Data dictionary · 数据字典
类型来自本项目 PBIP，数据库约束和精度见 [DDL](../sql/02_create_tables.sql)。键值只在当前快照内有效。
## dim_component · 部件完整原文
| Field | BI type | Meaning |
|---|---|---|
| component | string | 官方完整部件标签 |
| system | string | 首个冒号前的标签 |
| component_key | int64 | 部件代理键 |
## dim_date · 连续自然日
| Field | BI type | Meaning |
|---|---|---|
| day | dateTime | 本地业务日，工单为开始日，出库为月末，产品为接收日 |
| yr | int64 | 公历年份 |
| mo | string | 年月 YYYY-MM |
## dim_model · 品牌 × 车型 × 车型年
| Field | BI type | Meaning |
|---|---|---|
| make | string | 官方品牌 |
| model | string | 限定车型名 |
| model_year | int64 | 车型年 |
| model_key | int64 | 车型年代理键 |
## dim_site · 维修站点
| Field | BI type | Meaning |
|---|---|---|
| site | string | EM 东区或 FS 西区 |
| label | string | 站点标签 |
## dim_unit · 设备编号代理键
| Field | BI type | Meaning |
|---|---|---|
| unit_key | int64 | 设备本地代理键，不能跨快照拼接 |
## fact_bus_cost · 2020 场站 × 车队
| Field | BI type | Meaning |
|---|---|---|
| depot | string | 公交场站 |
| fleet | string | BEB 纯电公交或 CNG 对照组 |
| report_page | int64 | 报告 PDF 物理页，从 1 起算 |
| miles | double | 成本表运营英里 |
| parts_usd | double | 公交配件美元 |
| labor_hours | double | 报告工时，显示值已舍入 |
| labor_usd | double | 统一费率人工美元 |
| standard_usd | double | 含计划保养的标准化维保美元 |
| per_bus | double | 报告每辆公交美元 |
| per_mile | double | 报告每英里美元 |
## fact_complaints · 投诉号 × 车型年键 × 部件键
| Field | BI type | Meaning |
|---|---|---|
| event_id | string | ODINO 或 CAMPNO，分别去重 |
| day | dateTime | 本地业务日，工单为开始日，出库为月末，产品为接收日 |
| model_key | int64 | 车型年代理键 |
| component_key | int64 | 部件代理键 |
## fact_issues · 站点 × 月末
| Field | BI type | Meaning |
|---|---|---|
| day | dateTime | 本地业务日，工单为开始日，出库为月末，产品为接收日 |
| site | string | EM 东区或 FS 西区 |
| stock_issue_value | int64 | 常备件出库美元 |
| special_order_issue_value | int64 | 专项订购件出库美元 |
| total_issue_value | int64 | 来源出库总美元 |
| total_issue_quantity | int64 | 出库件数 |
| part_delay_count | int64 | 来源配件延迟计数 |
| part_delay_hours | int64 | 来源配件延迟小时 |
| delta | int64 | 总额减两项分额，美元 |
| flag | int64 | 负值、缺失或金额不平 |
## fact_recalls · 活动号 × 车型年键 × 部件键
| Field | BI type | Meaning |
|---|---|---|
| event_id | string | ODINO 或 CAMPNO，分别去重 |
| day | dateTime | 本地业务日，工单为开始日，出库为月末，产品为接收日 |
| model_key | int64 | 车型年代理键 |
| component_key | int64 | 部件代理键 |
## fact_service_orders · 一张关闭 REPAIR 工单
| Field | BI type | Meaning |
|---|---|---|
| order_key | int64 | 工单本地代理键 |
| unit_key | int64 | 设备本地代理键，不能跨快照拼接 |
| day | dateTime | 本地业务日，工单为开始日，出库为月末，产品为接收日 |
| site | string | EM 东区或 FS 西区 |
| reason | string | 维修原因原始代码，UNK 表示缺失 |
| start_at | dateTime | 原始开单时间 |
| end_at | dateTime | 原始结束时间 |
| minutes | double | 有效时差，分钟 |
| has_delay | int64 | 来源延迟标记 |
| gap_days | double | 与上一开单日的差，首单空 |
| next_days | double | 至下一开单日的差，末单空 |
| long_flag | int64 | 超过站点全期 P99 |
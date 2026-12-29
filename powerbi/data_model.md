# Power BI Desktop · 项目与模型

Desktop 2.161.851.0 已在 Windows 本机打开、刷新并另存原生 PBIX。Git 提供 [PBIP 项目](EV_Aftersales_Dashboard.pbip)、PBIR 页面、[TMSL 语义模型](EV_Aftersales_Dashboard.SemanticModel/model.bim)、[36 个度量值](dax_measures.dax)、[Power Query](power_query) 和 [主题](theme.json)。模型采用 model.bim，保留 Desktop 提供的 TMDL 可选升级路径。不要将 TMDL 与 model.bim 同时加入同一模型。

1. 克隆完整目录，依照[复现说明](../docs/Reproduction_Guide.md)生成 data/processed。使用文件导入可免去 Desktop 配置数据库凭据。MySQL 用于查询与对账，PBIP 读同批 CSV。
2. 使用 Desktop 打开 .pbip。在“转换数据 → 编辑参数”中把 DataFolder 设为本机 data/processed 文件夹，使用正斜杠，无末尾斜杠。默认值面向原项目路径。也可在首次打开前修改 model.bim 的 DataFolder expression。独立 .pq 仅供审阅。
3. 点击“刷新”，如有待处理查询选择“应用更改”。首次打开缺少缓存时数值可暂为空。首次刷新需要本地 CSV 文件权限。保存时可保留现有 TMSL。原作者电脑上的 .pbix 带刷新缓存，可离线查看，勿上传。
4. 页面顶部选择年份、站点或品牌车型。编辑模式按 Ctrl 点击页导航或直接点击底部页签。鼠标指向数据点查看内置提示，趋势图的层级箭头从年下钻至月。第 1 页按月排查超长单，第 2 页核对出库金额，公交表固定为 2020。第 3 页只追踪设备。第 4 页区分投诉和召回。明细表可滚动。逐单复核使用本机 v_review。
5. [数据库 ER](../assets/architecture/er.png) 与 11 个单向多对一关系一致。dim_date 跨 2022–25，day 唯一连续。仅共享日历。服务与配件共享 dim_site，产品事件共享 dim_model 和 dim_component。fact_bus_cost 为独立基准。未启用双向筛选。
6. 成本单月环比需要一个月份上下文。每月出库以月末为键，按年或完整月筛选。重复服务按当前筛选上下文重算，间隔及观察窗的上下单以原窗口计算。所有度量值存放在 fact_service_orders 便于查找，各度量值的事实来源由表达式决定。

[已运行的全部度量](../reports/dax_all.csv) 与 [2025 年 12 月](../reports/dax_dec2025.csv) 的查询结果来自 Desktop 本地分析引擎。无观察窗口、无基期或多月份汇总时部分值留空。Windows 可用 tests/check_dax.ps1 -Port 加当前 Desktop 端口复核。该脚本需要安装目录中的微软 ADOMD DLL。

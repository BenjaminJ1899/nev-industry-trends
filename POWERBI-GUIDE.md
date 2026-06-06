# Power BI 看板搭建指南 — 新能源汽车产业分析

> 跟着做，30-40 分钟出成品。每一步都写了"为什么"——面试时可以讲清楚设计思路。

---

## 准备：打开 Power BI Desktop

```
E:\powerBI-anzhuang\bin\PBIDesktop.exe
```

---

## 第一步：导入数据（5 分钟）

### 1.1 加载 4 个 CSV

1. 首页 → **获取数据** → **文本/CSV**
2. 依次加载这 4 个文件（都在 `powerbi_data/` 下）：

| 文件 | 内容 | 行数 |
|------|------|------|
| `nev_monthly.csv` | NEV 月度产销 | 1,690 |
| `mfr_top20_monthly.csv` | Top 20 厂商月度销量 | 795 |
| `global_ev_share.csv` | 全球 EV 份额 | 262 |
| `date_dim.csv` | 日期维度表 | 60 |

3. 每个文件加载时直接点**加载**（不用进 Power Query 编辑器）

### 1.2 为什么用 4 张表？

这是**星型模型**：一张日期维度表（date_dim）连接三张事实表。面试时说"我用了星型模型设计"比说"我导入了数据"高一个档次。

---

## 第二步：建立数据模型（5 分钟）

### 2.1 进入模型视图

左侧边栏第三个图标 → **模型视图**

### 2.2 建立关系

拖拽连线，建立以下 3 对关系：

| 从表.列 | 到表.列 | 关系类型 |
|---------|--------|---------|
| `date_dim[Date]` → `nev_monthly[Date]` | 一对多 |
| `date_dim[Date]` → `mfr_top20_monthly[Date]` | 一对多 |
| `date_dim[Date]` → `global_ev_share[Date]` | 一对多 |

**操作**：拖动 `date_dim` 的 `Date` 列到另一张表的 `Date` 列，Power BI 会自动识别为一对多关系。三张表各做一次。

### 2.3 隐藏外键

在模型视图中，右键三张事实表的 `Date` 列 → **在报表视图中隐藏**。这样用户筛选日期时只用 `date_dim[Date]`，不会搞混。

---

## 第三步：创建度量值（10 分钟）

右侧 **数据** 窗格 → 右键 `nev_monthly` → **新建度量值**。逐个粘贴以下 DAX：

```dax
-- 基础度量值（放在 nev_monthly 表）
Total Production = SUM(nev_monthly[Production])
Total Sales = SUM(nev_monthly[Sales])

Sales YoY% = 
VAR CurrentSales = [Total Sales]
VAR PrevYearSales = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(date_dim[Date]))
RETURN DIVIDE(CurrentSales - PrevYearSales, PrevYearSales)

BEV Sales = CALCULATE([Total Sales], nev_monthly[FuelType] = "纯电动")
PHEV Sales = CALCULATE([Total Sales], nev_monthly[FuelType] = "插电式混合动力")

BEV Share% = DIVIDE([BEV Sales], [Total Sales])

-- 月度环比
Sales MoM% = 
VAR CurrentSales = [Total Sales]
VAR PrevMonthSales = CALCULATE([Total Sales], DATEADD(date_dim[Date], -1, MONTH))
RETURN DIVIDE(CurrentSales - PrevMonthSales, PrevMonthSales)

-- 全球份额度量值（放在 global_ev_share 表）
Latest EV Share = 
VAR LatestDate = MAX(global_ev_share[Date])
RETURN CALCULATE(MAX(global_ev_share[EVShare]), global_ev_share[Date] = LatestDate)

-- 厂商度量值（放在 mfr_top20_monthly 表）
Mfr Total Sales = SUM(mfr_top20_monthly[Sales])
Mfr Rank = RANKX(ALL(mfr_top20_monthly[Manufacturer]), [Mfr Total Sales], , DESC)
```

**面试时怎么说**：> "我用 DAX 写了 10 个度量值，包括时间智能函数（SAMEPERIODLASTYEAR）和筛选上下文控制（CALCULATE + FILTER）。BEV 和 PHEV 的拆分用的不是新建列而是度量值——这样切换筛选条件时计算自动跟随，不需要维护多套数据。"

---

## 第四步：搭建报表页（15 分钟）

### 页 1：产销趋势（核心页）

**布局**：上排 4 个卡片 → 下方折线图占满

| 视觉 | 字段 | 格式 |
|------|------|------|
| 卡片 1 | `Total Production` | 标题"累计产量"，显示单位"万辆"（度量值格式 → 除以 10000） |
| 卡片 2 | `Total Sales` | 同上 |
| 卡片 3 | `BEV Share%` | 标题"BEV 占比"，格式 % |
| 卡片 4 | `Sales YoY%` | 标题"同比增速"，格式 % |
| 折线图 | X=`date_dim[Date]`，Y=`Total Sales`，次 Y 轴=`Sales YoY%` | 折线+柱形组合图，标题"NEV 月度销量与同比增速" |

切片器：`date_dim[Year]`，下拉模式，放在页面左上角

### 页 2：品牌竞争格局

| 视觉 | 配置 |
|------|------|
| 柱形图 | Y=`Manufacturer`，X=`Mfr Total Sales`，排序降序，Top 10 |
| 折线图 | X=`Date`，Y=`Mfr Total Sales`，图例=`Manufacturer`，筛选器限定 Top 5 |
| 卡片 | `Mfr Rank`，标题"比亚迪排名"（需配合筛选器锁定 Manufacturer="比亚迪股份公司"） |

### 页 3：全球对比

| 视觉 | 配置 |
|------|------|
| 折线图 | X=`Date`，Y=`EVShare`，图例=`Country`，筛选器限定 7 个目标国家 |
| 表格 | 列=`Country`、`Latest EV Share`，按 EVShare 降序 |

**目标国家**：中国、挪威、瑞典、德国、英国、美国、日本

### 页 4：概览（放简历截图用）

- 1 个标题文本框："中国新能源汽车产业概览（2018-2022）"
- 3 个核心 KPI 卡片（总销量、BEV 占比、CR5 集中度）
- 1 张产销量折线图（来自页 1）
- 1 张品牌 Top 5 柱形图（来自页 2）

这一页是专门给简历截图的——信息密度高，一眼看出你在分析什么。

---

## 第五步：保存与导出（2 分钟）

### 5.1 保存为 PBIP 格式

文件 → 另存为 → 选择 `Power BI Project (.pbip)`

保存到 `e:\SQL-xuexi\新能源汽车有关数据\powerbi\`

PBIP 是文本格式（TMDL + JSON），可以进 Git 版本管理。

### 5.2 导出截图

页 4（概览页）→ 截图保存为 `powerbi_dashboard.png` → 放到简历和 README 里。

---

## 面试时怎么说这个看板

> "我用 Power BI 给新能源汽车项目搭了一个交互式看板。数据模型用了星型架构——一张日期维度表连三张事实表。写了 10 个 DAX 度量值，包括时间智能和 CALCULATE 筛选上下文。项目文件用 PBIP 文本格式保存，可以通过 Git 追踪变更。"

**关键词命中**：星型模型、星型架构、维度表、事实表、DAX、度量值、时间智能、CALCULATE、PBIP、Git 版本管理。

---

## 常见问题速查

| 问题 | 解决 |
|------|------|
| CSV 中文乱码 | 重新导入，编码选 "UTF-8" |
| 关系连不上 | 检查两列数据类型是否一致（都应该是日期） |
| 度量值报错 | 检查表名和列名是否与 DAX 中完全一致 |
| 图表不显示数据 | 检查视觉级筛选器是否清空 |
| 卡片显示"万辆" | 在度量值外套 `DIVIDE([度量值], 10000)` |

---

*这份指南跟着知识库 16 篇 Power BI 教程的思路写的——先搞懂完整工作流再动手。*

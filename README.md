# 国内多平台电商客户价值与退货分析

基于国内多平台电商公开订单数据集（淘宝 / 天猫 / 京东 / 拼多多 / 抖音，2025 年全年）的端到端数据分析项目：从数据清洗、探索性分析、RFM 客户分层、同期群留存、退货分析，到退货风险预测基线模型，最终给出可落地的运营与风控建议。

## 🎯 业务问题

- 收入来自哪些平台、地区和品类？
- 客户可以分成哪几类，哪些高价值客户正在流失？
- 哪些订单更容易退货，如何提前识别？

## 🧰 技术栈

- **Python：** pandas、numpy、scikit-learn、matplotlib、seaborn
- **SQL：** SQLite 窗口函数（RFM、同期群留存、退货率），见 `sql/analysis_queries.sql`
- **分析方法：** KPI 概览、RFM 分层、同期群分析、品类/平台/地区拆解、退货风险分类基线
- **可复现：** 模块化 `src/` 流水线，清洗后的宽表、图表和模型指标均有保存

## 📁 目录结构

### 入库的源码与文档（GitHub 可见）

```
china-ecommerce-analytics/
├── README.md                  # 项目说明（本文件）
├── RESUME.md                  # 简历项目描述（中英双语）
├── AI_ASSISTANCE.md           # AI 协助声明
├── requirements.txt           # Python 依赖
├── data/
│   └── DATA_SOURCES.md        # 数据来源、字段与清洗口径
├── notebooks/
│   └── 01_电商分析全流程演示.ipynb
├── src/
│   ├── config.py             # 路径、随机种子、中文字体配置
│   ├── data_prep.py          # 清洗与宽表构建
│   ├── analysis.py           # EDA、RFM、同期群、退货分析与图表
│   ├── modeling.py          # 退货风险预测基线模型
│   ├── run_sql.py           # 导入 SQLite 并执行 SQL 查询
│   ├── run_all.py           # 一键跑通全流程
│   └── build_notebook.py     # 生成演示 notebook
├── sql/
│   └── analysis_queries.sql  # 9 条业务 SQL（KPI / RFM / 留存 / 退货率）
├── reports/
│   ├── analysis_report.md    # 完整分析结论与业务建议
│   └── kpi_summary.json      # 核心 KPI 汇总
└── models/
    ├── metrics.json          # 模型评估指标
    └── feature_importance.csv # 特征重要性
```

### 流水线生成的本地产物（运行 `python src/run_all.py` 后生成，不入库）

```
data/raw/                      # 原始订单 CSV（按 DATA_SOURCES.md 下载后放入）
data/processed/                # 清洗后宽表：orders_enriched、customers、rfm_segments 等
reports/figures/               # 9 张图表（PNG / SVG）：
│                              # monthly_trend、revenue_by_platform / region / category、
│                              # rfm_segments、cohort_retention、return_by_category / review、
│                              # feature_importance
reports/sql_results/           # Q1–Q9 SQL 查询结果 CSV
reports/ecommerce.db           # SQLite 数据库
models/test_predictions.csv    # 测试集退货概率
```

## 🚀 快速开始

```bash
pip install -r requirements.txt

# 1. 按 data/DATA_SOURCES.md 下载数据，放入 data/raw/ecommerce_orders.csv
# 2. 一键运行全流程
python src/run_all.py
```

也可分步执行：

```bash
python src/data_prep.py     # 清洗数据，生成宽表
python src/analysis.py      # EDA、RFM、留存、图表
python src/modeling.py       # 训练并评估退货风险模型
python src/run_sql.py        # 执行 SQL 查询并导出结果
```

## 📊 核心结论

| 指标 | 数值 |
|------|-----:|
| 有效订单数 | 151,826 |
| GMV（元） | 1.20 亿 |
| 客单价（元） | 787.23 |
| 下单用户数 | 28,856 |
| 退货率 | 3.04% |
| 平均评价 | 4.21 / 5 |

- 收入集中在北上广深杭等一线/新一线城市；服装鞋帽为 GMV 第一大品类，退货率也最高。
- 重要价值 + 忠诚客户贡献约 59% GMV；高价值沉默客户持有约 27% 历史金额，是召回重点。
- 评价星级与退货相关性弱，差评不能替代退货风险信号。
- 退货风险模型（随机森林）测试集 ROC-AUC 0.634、PR-AUC 0.049，可作为订单风险排序基线。

完整结论与建议：[`reports/analysis_report.md`](reports/analysis_report.md)

## 🤖 AI 协助说明

见 [`AI_ASSISTANCE.md`](AI_ASSISTANCE.md)：代码与分析在 AI 协助下完成，所有指标均对照原始数据核验，可通过 `python src/run_all.py` 复现；模型局限性已在报告中如实说明。
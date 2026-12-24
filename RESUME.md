# 简历项目描述

## 项目名称
国内多平台电商客户价值与退货分析

## 一句话概述
基于 15.2 万条国内多平台电商订单（淘宝/天猫/京东/拼多多/抖音），完成数据清洗、RFM 客户分层、同期群留存与退货风险建模，输出可落地的运营与风控建议。

## 中文项目 bullet（中文简历直接用）

- 处理 15.2 万条有效电商订单（GMV 约 1.2 亿元、2.89 万用户），用 pandas 完成订单/用户宽表清洗与构建，覆盖平台、地区、品类、支付渠道、评价、退货等 20+ 字段。
- 搭建 KPI 与探索性分析框架（月度 GMV/客单价、平台/地区/品类拆解），定位收入集中在一线及新一线城市、服装鞋帽品类退货率最高（4.0%）等业务结论。
- 用 SQL 窗口函数实现 RFM 五分打分与 9 类客户分层，结合同期群留存分析，识别出持有约 27% 历史金额、已沉默 110–143 天的高价值流失预警人群。
- 训练类权重平衡的逻辑回归与随机森林模型预测订单退货风险（时序切分、Pipeline 防泄漏），在 3% 正例的不平衡场景下报告 ROC-AUC / PR-AUC / 精确率召回率，并输出特征重要性。
- 基于分析结果给出高价值客户召回、高退货品类尺码核验、风险订单前置干预等业务建议。

## English bullets (for bilingual / international resume)

- Processed 152K valid e-commerce orders (GMV ~120M CNY, 28.9K users) across five Chinese platforms (Taobao, Tmall, JD, Pinduoduo, Douyin); built clean order- and customer-level tables with pandas covering 20+ fields including platform, region, category, payment channel, review and return flag.
- Ran KPI and exploratory analysis (monthly GMV/AOV, platform/region/category breakdowns), identifying geographic concentration in tier-1 cities and the highest return rate (4.0%) in the apparel category.
- Implemented RFM quintile scoring and a 9-segment customer classification plus cohort retention analysis with SQL window functions; isolated high-value dormant customers holding ~27% of past revenue.
- Trained class-weighted Logistic Regression and Random Forest models to predict order return risk with temporal train/test split and leakage-free pipelines; reported ROC-AUC, PR-AUC, precision/recall under 3% positive class imbalance and inspected feature importance.
- Translated findings into recommendations on high-value customer win-back, size verification for high-return categories, and proactive intervention on high-risk orders.

## 技能标签
`Python` `pandas` `SQL (窗口函数)` `RFM 分层` `同期群留存` `探索性数据分析` `分类建模` `随机森林` `逻辑回归` `scikit-learn` `matplotlib` `seaborn` `业务洞察`

## 面试讲解要点（Q&A）

1. **为什么剔除已取消订单？** 经营分析只反映已成交的真实收入，取消订单不构成实际 GMV。
2. **为什么预测退货而不是复购？** 该数据集复购率约 94%，标签近乎全正，分类没有区分度；退货率约 3% 且有明确业务价值，更适合做不平衡分类基线。
3. **不平衡场景为什么看 PR-AUC？** 正例仅约 3%，准确率会被负例主导，PR-AUC 更能反映少数类（退货订单）的排序能力。
4. **如何防止数据泄漏？** 按月份做时序切分，入模特征不使用评价、订单状态等下单后才产生的字段，填充与编码全部放在 Pipeline 内按折拟合。
5. **模型局限是什么？** 缺少尺码、浏览、客服、退换原因等关键特征，模型目前是风险排序基线，上线需补充行为与售后数据并在真实样本上验证。
6. **RFM 分层规则？** Recency/Frequency/Monetary 各五分，近期、高频、高消费得高分；再按分值组合成重要价值、忠诚、流失预警、流失风险等可运营层级。

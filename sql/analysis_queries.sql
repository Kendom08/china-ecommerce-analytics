-- =============================================================
-- 国内多平台电商客户价值与退货分析 - SQL 查询
-- 表：orders_enriched（订单级）、customers（客户级）
-- 方言：SQLite；窗口函数可平移到 PostgreSQL / MySQL 8.0+
-- =============================================================

-- Q1. 核心经营指标
SELECT
  COUNT(*)                                            AS 有效订单数,
  ROUND(SUM(revenue), 2)                              AS GMV,
  ROUND(AVG(revenue), 2)                              AS 客单价,
  COUNT(DISTINCT user_id)                             AS 下单用户数,
  ROUND(AVG(CASE WHEN is_return = 1 THEN 1.0 ELSE 0 END), 4) AS 退货率,
  ROUND(AVG(review), 3)                                AS 平均评价
FROM orders_enriched;

-- Q2. 月度 GMV、订单量与客单价
SELECT
  order_month,
  COUNT(DISTINCT order_id)                            AS 订单数,
  ROUND(SUM(revenue), 2)                               AS GMV,
  ROUND(AVG(revenue), 2)                               AS 客单价
FROM orders_enriched
GROUP BY order_month
ORDER BY order_month;

-- Q3. 各平台 GMV 与退货率
SELECT
  platform,
  COUNT(DISTINCT order_id)                             AS 订单数,
  ROUND(SUM(revenue), 2)                               AS GMV,
  ROUND(AVG(CASE WHEN is_return = 1 THEN 1.0 ELSE 0 END), 4) AS 退货率
FROM orders_enriched
GROUP BY platform
ORDER BY GMV DESC;

-- Q4. GMV 排名前 12 的地区
SELECT
  region,
  COUNT(DISTINCT order_id)                             AS 订单数,
  ROUND(SUM(revenue), 2)                               AS GMV
FROM orders_enriched
GROUP BY region
ORDER BY GMV DESC
LIMIT 12;

-- Q5. 各品类 GMV 与退货率
SELECT
  category,
  COUNT(DISTINCT order_id)                             AS 订单数,
  ROUND(SUM(revenue), 2)                               AS GMV,
  ROUND(AVG(CASE WHEN is_return = 1 THEN 1.0 ELSE 0 END), 4) AS 退货率
FROM orders_enriched
GROUP BY category
ORDER BY GMV DESC;

-- Q6. SQL 版 RFM 分层
WITH rfm AS (
  SELECT
    user_id,
    CAST(julianday((SELECT MAX(purchase_date) FROM orders_enriched))
         - julianday(MAX(purchase_date)) AS INTEGER)  AS recency_days,
    COUNT(DISTINCT order_id)                            AS frequency,
    ROUND(SUM(revenue), 2)                               AS monetary
  FROM orders_enriched
  GROUP BY user_id
),
scored AS (
  SELECT
    *,
    CAST(NTILE(5) OVER (ORDER BY recency_days DESC) AS INTEGER) AS r_score,
    CAST(NTILE(5) OVER (ORDER BY frequency ASC)     AS INTEGER) AS f_score,
    CAST(NTILE(5) OVER (ORDER BY monetary ASC)      AS INTEGER) AS m_score
  FROM rfm
)
SELECT
  CASE
    WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN '重要价值客户'
    WHEN r_score >= 3 AND f_score >= 3 THEN '忠诚客户'
    WHEN r_score >= 4 AND f_score <= 2 AND m_score >= 3 THEN '潜力新客'
    WHEN frequency = 1 AND r_score >= 4 THEN '新客户'
    WHEN r_score <= 2 AND f_score >= 4 THEN '高价值流失预警'
    WHEN r_score <= 2 AND f_score >= 2 THEN '流失风险客户'
    WHEN frequency = 1 AND r_score <= 1 THEN '流失客户'
    ELSE '一般维持客户'
  END AS 客户分层,
  COUNT(*)                        AS 客户数,
  ROUND(SUM(monetary), 2)         AS 贡献金额
FROM scored
GROUP BY 客户分层
ORDER BY 贡献金额 DESC;

-- Q7. 月度同期群留存率
WITH base AS (
  SELECT
    user_id,
    order_id,
    STRFTIME('%Y-%m', purchase_date)                    AS order_month,
    STRFTIME('%Y-%m', MIN(purchase_date)
              OVER (PARTITION BY user_id))              AS cohort_month
  FROM orders_enriched
),
periods AS (
  SELECT
    user_id,
    cohort_month,
    CAST((STRFTIME('%Y', order_month) - STRFTIME('%Y', cohort_month)) * 12
         + (STRFTIME('%m', order_month) - STRFTIME('%m', cohort_month)) AS INTEGER) AS period
  FROM base
),
cohort_size AS (
  SELECT cohort_month, COUNT(DISTINCT user_id) AS size
  FROM periods
  GROUP BY cohort_month
)
SELECT
  p.cohort_month,
  p.period,
  COUNT(DISTINCT p.user_id) AS 活跃用户,
  c.size AS cohort_size,
  ROUND(1.0 * COUNT(DISTINCT p.user_id) / c.size, 3) AS 留存率
FROM periods p
JOIN cohort_size c ON p.cohort_month = c.cohort_month
GROUP BY p.cohort_month, p.period
ORDER BY p.cohort_month, p.period;

-- Q8. 各渠道退货率
SELECT
  channel,
  COUNT(DISTINCT order_id)                             AS 订单数,
  ROUND(AVG(CASE WHEN is_return = 1 THEN 1.0 ELSE 0 END), 4) AS 退货率
FROM orders_enriched
GROUP BY channel
ORDER BY 退货率 DESC;

-- Q9. 各品类购买用户数与退货率
SELECT
  category,
  COUNT(DISTINCT user_id)                              AS 购买用户数,
  ROUND(AVG(CASE WHEN is_return = 1 THEN 1.0 ELSE 0 END), 4) AS 退货率
FROM orders_enriched
GROUP BY category
ORDER BY 购买用户数 DESC;

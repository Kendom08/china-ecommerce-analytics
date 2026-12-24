import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from config import PROCESSED, FIGURES, REPORTS, FIG_DPI

sns.set_theme(style="whitegrid", palette="viridis")
plt.rcParams["figure.dpi"] = FIG_DPI


def save_fig(fig, name):
    fig.savefig(FIGURES / f"{name}.png", bbox_inches="tight")
    fig.savefig(FIGURES / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)


def load():
    orders = pd.read_csv(PROCESSED / "orders_enriched.csv", parse_dates=["purchase_date"])
    customers = pd.read_csv(PROCESSED / "customers.csv", parse_dates=["first_order", "last_order"])
    return orders, customers


def kpis(orders, customers):
    kpi = {
        "统计周期": f"{orders['purchase_date'].min().date()} ~ {orders['purchase_date'].max().date()}",
        "有效订单数": int(len(orders)),
        "成交总额GMV(元)": round(float(orders["revenue"].sum()), 2),
        "客单价(元)": round(float(orders["revenue"].mean()), 2),
        "下单用户数": int(customers["user_id"].nunique()),
        "复购率": round(float(customers["repeat"].mean()), 4),
        "退货率": round(float(orders["is_return"].mean()), 4),
        "平均评价": round(float(orders["review"].mean()), 3),
    }
    with open(REPORTS / "kpi_summary.json", "w", encoding="utf-8") as f:
        json.dump(kpi, f, ensure_ascii=False, indent=2)
    return kpi


def trend(orders):
    monthly = orders.groupby("order_month").agg(
        revenue=("revenue", "sum"),
        orders=("order_id", "nunique"),
        aov=("revenue", "mean"),
    ).reset_index()
    fig, ax1 = plt.subplots(figsize=(10, 4.5))
    ax1.plot(monthly["order_month"], monthly["revenue"] / 10000, color="#2a9d8f", marker="o", ms=4, label="GMV(万元)")
    ax1.set_ylabel("GMV(万元)", color="#2a9d8f")
    ax2 = ax1.twinx()
    ax2.bar(monthly["order_month"], monthly["orders"], color="#e9c46a", alpha=0.45, label="订单数")
    ax2.set_ylabel("订单数", color="#b08900")
    ax1.set_title("月度 GMV 与订单量趋势")
    ax1.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    save_fig(fig, "monthly_trend")
    monthly.to_csv(PROCESSED / "monthly_trend.csv", index=False)
    return monthly


def platform(orders):
    pf = orders.groupby("platform").agg(
        revenue=("revenue", "sum"), orders=("order_id", "nunique"), return_rate=("is_return", "mean")
    ).sort_values("revenue", ascending=False).reset_index()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(data=pf, x="platform", y="revenue", ax=ax, color="#457b9d")
    ax.set_title("各平台 GMV 对比")
    ax.set_xlabel("平台")
    ax.set_ylabel("GMV(元)")
    fig.tight_layout()
    save_fig(fig, "revenue_by_platform")
    pf.to_csv(PROCESSED / "revenue_by_platform.csv", index=False)
    return pf


def region(orders):
    rg = orders.groupby("region").agg(
        revenue=("revenue", "sum"), orders=("order_id", "nunique")
    ).sort_values("revenue", ascending=False).head(12).reset_index()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    sns.barplot(data=rg, y="region", x="revenue", ax=ax, color="#2a9d8f")
    ax.set_title("GMV 排名前 12 的地区")
    ax.set_xlabel("GMV(元)")
    ax.set_ylabel("地区")
    fig.tight_layout()
    save_fig(fig, "revenue_by_region")
    rg.to_csv(PROCESSED / "revenue_by_region.csv", index=False)
    return rg


def category(orders):
    cat = orders.groupby("category").agg(
        revenue=("revenue", "sum"), orders=("order_id", "nunique"), return_rate=("is_return", "mean")
    ).sort_values("revenue", ascending=False).reset_index()
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(data=cat, y="category", x="revenue", ax=ax, color="#264653")
    ax.set_title("各品类 GMV 对比")
    ax.set_xlabel("GMV(元)")
    ax.set_ylabel("品类")
    fig.tight_layout()
    save_fig(fig, "revenue_by_category")
    cat.to_csv(PROCESSED / "revenue_by_category.csv", index=False)
    return cat


def add_rfm(customers):
    df = customers.copy()
    df["R_score"] = pd.qcut(df["recency_days"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1])
    df["F_score"] = pd.qcut(df["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5])
    df["M_score"] = pd.qcut(df["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5])
    for col in ("R_score", "F_score", "M_score"):
        df[col] = df[col].astype(int)

    def segment(row):
        r, f, m = row["R_score"], row["F_score"], row["M_score"]
        if r >= 4 and f >= 4 and m >= 4:
            return "重要价值客户"
        if r >= 3 and f >= 3:
            return "忠诚客户"
        if r >= 4 and f <= 2 and m >= 3:
            return "潜力新客"
        if row["frequency"] == 1 and r >= 4:
            return "新客户"
        if row["frequency"] == 1 and r in (2, 3):
            return "待观察客户"
        if r <= 2 and f >= 4:
            return "高价值流失预警"
        if r <= 2 and f >= 2:
            return "流失风险客户"
        if row["frequency"] == 1 and r <= 1:
            return "流失客户"
        return "一般维持客户"

    df["segment"] = df.apply(segment, axis=1)
    df.to_csv(PROCESSED / "customers_rfm.csv", index=False)

    seg = df.groupby("segment").agg(
        customers=("user_id", "nunique"),
        monetary=("monetary", "sum"),
        avg_recency=("recency_days", "mean"),
        avg_frequency=("frequency", "mean"),
    ).sort_values("monetary", ascending=False).reset_index()
    seg["monetary_share"] = (seg["monetary"] / seg["monetary"].sum()).round(3)
    seg.to_csv(PROCESSED / "rfm_segments.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(data=seg, y="segment", x="customers", ax=ax, color="#264653")
    ax.set_title("各 RFM 分层客户数量")
    ax.set_xlabel("客户数")
    ax.set_ylabel("")
    fig.tight_layout()
    save_fig(fig, "rfm_segments")
    return df, seg


def cohort_retention(orders):
    df = orders[["order_id", "user_id", "purchase_date"]].copy()
    df["order_month"] = df["purchase_date"].dt.to_period("M")
    first = df.groupby("user_id")["order_month"].min().rename("cohort")
    df = df.merge(first, on="user_id")
    df["period"] = (df["order_month"] - df["cohort"]).apply(lambda x: x.n)

    cohort_size = df.groupby("cohort")["user_id"].nunique().rename("cohort_size")
    active = df.groupby(["cohort", "period"])["user_id"].nunique().rename("active").reset_index()
    active = active.merge(cohort_size, on="cohort")
    active["retention"] = (active["active"] / active["cohort_size"]).round(3)

    matrix = active.pivot(index="cohort", columns="period", values="retention")
    matrix.to_csv(PROCESSED / "cohort_retention.csv")

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(matrix, annot=True, fmt=".0%", cmap="YlGnBu", vmin=0, vmax=1, ax=ax, cbar_kws={"label": "留存率"})
    ax.set_title("月度同期群留存率")
    ax.set_xlabel("首单后月数")
    ax.set_ylabel("获客月份")
    fig.tight_layout()
    save_fig(fig, "cohort_retention")
    return active, matrix


def return_analysis(orders):
    cat_ret = orders.groupby("category").agg(
        orders=("order_id", "nunique"), return_rate=("is_return", "mean")
    ).sort_values("return_rate", ascending=False).reset_index()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    sns.barplot(data=cat_ret, y="category", x="return_rate", ax=ax, color="#e76f51")
    ax.set_title("各品类退货率")
    ax.set_xlabel("退货率")
    ax.set_ylabel("品类")
    fig.tight_layout()
    save_fig(fig, "return_by_category")
    cat_ret.to_csv(PROCESSED / "return_by_category.csv", index=False)

    review_ret = orders.groupby("review").agg(
        orders=("order_id", "nunique"), return_rate=("is_return", "mean")
    ).reset_index()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(data=review_ret, x="review", y="return_rate", ax=ax, color="#e76f51")
    ax.set_title("评价星级与退货率")
    ax.set_xlabel("评价星级")
    ax.set_ylabel("退货率")
    fig.tight_layout()
    save_fig(fig, "return_by_review")
    review_ret.to_csv(PROCESSED / "return_by_review.csv", index=False)
    return cat_ret, review_ret


def run():
    orders, customers = load()
    summary = kpis(orders, customers)
    trend(orders)
    platform(orders)
    region(orders)
    category(orders)
    _, seg = add_rfm(customers)
    cohort_retention(orders)
    return_analysis(orders)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("\nRFM 分层:\n", seg.to_string(index=False))


if __name__ == "__main__":
    run()

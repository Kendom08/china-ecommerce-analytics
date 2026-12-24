import pandas as pd
from config import RAW, PROCESSED

RENAME = {
    "订单编号": "order_id",
    "用户账号": "user_id",
    "电商平台": "platform",
    "商品名": "product",
    "商品属性": "category",
    "商品公司": "brand",
    "商品单价": "unit_price",
    "支付金额": "revenue",
    "用户性别": "gender",
    "邮递地区": "region",
    "支付方式": "payment",
    "是否退货": "is_return",
    "购买日期": "purchase_date",
    "支付时间": "pay_time",
    "用户注册日期": "register_date",
    "用户年龄": "age",
    "客户端渠道": "channel",
    "商品评价": "review",
    "物流公司": "logistics",
    "订单状态": "status",
    "购买数量": "quantity",
    "搜索关键词": "keyword",
}


def load_raw():
    df = pd.read_csv(RAW / "ecommerce_orders.csv")
    df = df.rename(columns=RENAME)
    df["purchase_date"] = pd.to_datetime(df["purchase_date"])
    df["register_date"] = pd.to_datetime(df["register_date"])
    return df


def build_order_level():
    df = load_raw()
    df = df[df["status"] != "已取消"].copy()
    df = df[df["revenue"] > 0]
    df["is_return"] = (df["is_return"] == "是").astype(int)
    df["order_month"] = df["purchase_date"].dt.to_period("M").astype(str)
    df["tenure_days"] = (df.groupby("user_id")["purchase_date"].transform("min") - df["register_date"]).dt.days
    df["tenure_days"] = df["tenure_days"].clip(lower=0)
    df = df.dropna(subset=["user_id", "revenue"])
    df.to_csv(PROCESSED / "orders_enriched.csv", index=False)
    return df


def build_customer_level(orders=None):
    if orders is None:
        orders = pd.read_csv(PROCESSED / "orders_enriched.csv", parse_dates=["purchase_date"])

    ref_date = orders["purchase_date"].max()
    agg = orders.groupby("user_id").agg(
        first_order=("purchase_date", "min"),
        last_order=("purchase_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("revenue", "sum"),
        n_categories=("category", "nunique"),
        n_brands=("brand", "nunique"),
        n_platforms=("platform", "nunique"),
        avg_review=("review", "mean"),
        return_rate=("is_return", "mean"),
        region=("region", "first"),
        gender=("gender", "first"),
        age=("age", "first"),
    )
    agg["recency_days"] = (ref_date - agg["last_order"]).dt.days
    agg["aov"] = (agg["monetary"] / agg["frequency"]).round(2)
    agg["repeat"] = (agg["frequency"] >= 2).astype(int)
    agg["monetary"] = agg["monetary"].round(2)
    agg = agg.reset_index()
    agg.to_csv(PROCESSED / "customers.csv", index=False)
    return agg


if __name__ == "__main__":
    orders = build_order_level()
    customers = build_customer_level(orders)
    print(f"订单数: {orders.shape[0]}, 用户数: {customers.shape[0]}")
    print(f"退货率: {orders['is_return'].mean():.3f}, 复购率: {customers['repeat'].mean():.3f}")

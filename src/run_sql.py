import re
import sqlite3
import pandas as pd
from config import PROCESSED, REPORTS, ROOT

DB_PATH = REPORTS / "ecommerce.db"
SQL_PATH = ROOT / "sql" / "analysis_queries.sql"
OUT_DIR = REPORTS / "sql_results"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_db():
    conn = sqlite3.connect(DB_PATH)
    orders = pd.read_csv(PROCESSED / "orders_enriched.csv")
    customers = pd.read_csv(PROCESSED / "customers.csv")
    orders.to_sql("orders_enriched", conn, index=False, if_exists="replace")
    customers.to_sql("customers", conn, index=False, if_exists="replace")
    return conn


def split_queries(sql_text):
    cleaned = "\n".join(
        line for line in sql_text.splitlines() if not line.strip().startswith("--")
    )
    return [s.strip() for s in cleaned.split(";") if s.strip()]


def main():
    conn = load_db()
    queries = split_queries(SQL_PATH.read_text(encoding="utf-8"))
    for i, query in enumerate(queries, start=1):
        try:
            df = pd.read_sql_query(query, conn)
            df.to_csv(OUT_DIR / f"Q{i}.csv", index=False, encoding="utf-8-sig")
            print(f"Q{i}: {df.shape[0]} 行 x {df.shape[1]} 列")
        except Exception as e:
            print(f"Q{i} 执行失败: {e}")
    conn.close()


if __name__ == "__main__":
    main()

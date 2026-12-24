from data_prep import build_order_level, build_customer_level
import analysis
import modeling
import run_sql


def main():
    orders = build_order_level()
    build_customer_level(orders)
    analysis.run()
    modeling.run()
    run_sql.main()


if __name__ == "__main__":
    main()

import pandas as pd


def test_simulation_contains_200_products():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert len(results) == 200


def test_simulation_contains_3_warehouses():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert results["Warehouse_ID"].nunique() == 3


def test_fulfilled_sales_do_not_exceed_demand():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert (results["Sales_Fulfilled"] <= results["Total_Demand"]).all()


def test_lost_sales_match_demand_difference():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    difference = results["Total_Demand"] - results["Sales_Fulfilled"]

    assert (difference == results["Lost_Sales"]).all()


def test_service_levels_are_between_0_and_100():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert results["Service_Level"].between(0, 100).all()


def test_orders_are_non_negative():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert (results["Total_Orders"] >= 0).all()


def test_inventory_results_have_no_missing_values():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert results.isnull().sum().sum() == 0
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


def test_pending_order_columns_exist():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert "Pending_Order_Count" in results.columns
    assert "Pending_Order_Units" in results.columns


def test_pending_order_counts_are_non_negative():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert (results["Pending_Order_Count"] >= 0).all()


def test_pending_order_units_are_non_negative():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert (results["Pending_Order_Units"] >= 0).all()


def test_pending_order_metrics_have_no_missing_values():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert results["Pending_Order_Count"].notna().all()
    assert results["Pending_Order_Units"].notna().all()


def test_pending_remaining_days_column_exists():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert "Total_Pending_Remaining_Days" in results.columns


def test_pending_remaining_days_are_non_negative():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert (results["Total_Pending_Remaining_Days"] >= 0).all()


def test_average_pending_lead_time_column_exists():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert "Average_Pending_Lead_Time" in results.columns


def test_average_pending_lead_time_is_non_negative():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert (results["Average_Pending_Lead_Time"] >= 0).all()


def test_earliest_pending_arrival_day_column_exists():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    assert "Earliest_Pending_Arrival_Day" in results.columns


def test_pending_arrival_metrics_have_no_missing_values():
    results = pd.read_csv(
        "data/processed/multi_product_simulation_results.csv"
    )

    columns = [
        "Total_Pending_Remaining_Days",
        "Average_Pending_Lead_Time",
        "Earliest_Pending_Arrival_Day"
    ]

    assert results[columns].notna().all().all()
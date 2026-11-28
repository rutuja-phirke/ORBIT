
import pandas as pd

results = pd.read_csv(
    "data/processed/multi_product_simulation_results.csv"
)

total_demand = results["Total_Demand"].sum()
total_fulfilled = results["Sales_Fulfilled"].sum()
total_lost_sales = results["Lost_Sales"].sum()

overall_service_level = (
    total_fulfilled / total_demand * 100
    if total_demand > 0
    else 0
)

stockout_rate = (
    total_lost_sales / total_demand * 100
    if total_demand > 0
    else 0
)

average_inventory = results["Average_Inventory"].mean()
total_orders = results["Total_Orders"].sum()

results["Product_Service_Level"] = (
    results["Sales_Fulfilled"]
    / results["Total_Demand"]
    * 100
)

warehouse_metrics = results.groupby("Warehouse_ID").agg(
    Total_Demand=("Total_Demand", "sum"),
    Sales_Fulfilled=("Sales_Fulfilled", "sum"),
    Lost_Sales=("Lost_Sales", "sum"),
    Total_Orders=("Total_Orders", "sum"),
    Average_Inventory=("Average_Inventory", "mean")
)

warehouse_metrics["Service_Level"] = (
    warehouse_metrics["Sales_Fulfilled"]
    / warehouse_metrics["Total_Demand"]
    * 100
)

warehouse_metrics["Stockout_Rate"] = (
    warehouse_metrics["Lost_Sales"]
    / warehouse_metrics["Total_Demand"]
    * 100
)

product_risk = results.sort_values(
    "Lost_Sales",
    ascending=False
)

print("ORBIT INVENTORY PERFORMANCE ANALYTICS")
print("=" * 45)

print("\nOverall Metrics")
print("-" * 30)
print("Total Demand:", total_demand)
print("Sales Fulfilled:", total_fulfilled)
print("Lost Sales:", total_lost_sales)
print("Overall Service Level:", round(overall_service_level, 2), "%")
print("Stockout Rate:", round(stockout_rate, 2), "%")
print("Average Inventory:", round(average_inventory, 2))
print("Total Orders:", total_orders)

print("\nWarehouse Performance")
print("-" * 30)
print(warehouse_metrics.round(2))

print("\nTop 10 Products by Lost Sales")
print("-" * 30)

print(
    product_risk[
        [
            "Product_ID",
            "Warehouse_ID",
            "Total_Demand",
            "Lost_Sales",
            "Product_Service_Level"
        ]
    ].head(10).round(2)
)

warehouse_metrics.to_csv(
    "data/processed/warehouse_metrics.csv"
)

product_risk.to_csv(
    "data/processed/product_risk_analysis.csv",
    index=False
)

print("\nAnalytics files exported successfully!")

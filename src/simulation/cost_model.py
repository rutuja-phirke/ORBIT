import pandas as pd

results = pd.read_csv("data/processed/strategy_simulation_results.csv")

holding_cost_per_unit = 2
ordering_cost_per_order = 500
stockout_cost_per_unit = 20

summary = results.groupby("Strategy").agg(
    Average_Inventory=("Inventory", "mean"),
    Total_Orders=("Order_Quantity", lambda x: (x > 0).sum()),
    Total_Lost_Sales=("Lost_Sales", "sum"),
    Total_Demand=("Demand", "sum"),
    Sales_Fulfilled=("Sales_Fulfilled", "sum")
)

summary["Holding_Cost"] = (
    summary["Average_Inventory"] * holding_cost_per_unit * 30
)

summary["Ordering_Cost"] = (
    summary["Total_Orders"] * ordering_cost_per_order
)

summary["Stockout_Cost"] = (
    summary["Total_Lost_Sales"] * stockout_cost_per_unit
)

summary["Total_Cost"] = (
    summary["Holding_Cost"]
    + summary["Ordering_Cost"]
    + summary["Stockout_Cost"]
)

summary["Service_Level"] = (
    summary["Sales_Fulfilled"] / summary["Total_Demand"] * 100
)

summary = summary.round(2)

summary.to_csv("data/processed/financial_comparison.csv")

print("Financial Cost Evaluation Completed!\n")
print(summary.to_string())
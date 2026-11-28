import pandas as pd

forecasts = pd.read_csv("data/processed/demand_forecasts.csv")
inventory = pd.read_csv("data/processed/inventory.csv")

forecasts["Date"] = pd.to_datetime(forecasts["Date"])

forecast_demand = forecasts.groupby("Product_ID")["Predicted_Demand"].mean().reset_index()

forecast_demand = forecast_demand.rename(
    columns={"Predicted_Demand": "Forecast_Daily_Demand"}
)

inventory = inventory.merge(forecast_demand, on="Product_ID", how="left")

inventory["Safety_Stock"] = inventory["Forecast_Daily_Demand"] * 3

inventory["Target_Stock"] = (
    inventory["Forecast_Daily_Demand"] * inventory["Supplier_Lead_Time"]
    + inventory["Safety_Stock"]
    + inventory["Forecast_Daily_Demand"] * 7
)

inventory["Recommended_Order_Quantity"] = (
    inventory["Target_Stock"] - inventory["Current_Stock"]
).clip(lower=0).round().astype(int)

inventory["Recommendation"] = inventory["Recommended_Order_Quantity"].apply(
    lambda x: "Order" if x > 0 else "No Order"
)

inventory.to_csv(
    "data/processed/ml_replenishment_recommendations.csv",
    index=False
)

print("ML replenishment recommendations generated!")
print("Total products:", len(inventory))
print("Products requiring orders:", (inventory["Recommendation"] == "Order").sum())
print("Total recommended units:", inventory["Recommended_Order_Quantity"].sum())
print("\nTop 10 recommendations:")
print(
    inventory.sort_values("Recommended_Order_Quantity", ascending=False)
    [["Product_ID", "Current_Stock", "Forecast_Daily_Demand", "Supplier_Lead_Time", "Recommended_Order_Quantity", "Recommendation"]]
    .head(10)
)
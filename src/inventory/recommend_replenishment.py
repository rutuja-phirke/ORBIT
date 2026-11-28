import pandas as pd

inventory = pd.read_csv("data/processed/inventory_risk.csv")

inventory["Target_Stock"] = (
    inventory["Average_Daily_Demand"] * inventory["Supplier_Lead_Time"]
    + inventory["Safety_Stock"]
    + inventory["Average_Daily_Demand"] * 7
)

inventory["Recommended_Order_Quantity"] = (
    inventory["Target_Stock"] - inventory["Current_Stock"]
).clip(lower=0).round().astype(int)

inventory["Recommendation"] = inventory["Recommended_Order_Quantity"].apply(
    lambda x: "Order" if x > 0 else "No Order"
)

inventory.to_csv("data/processed/replenishment_recommendations.csv", index=False)

recommendations = inventory[inventory["Recommended_Order_Quantity"] > 0]

print("Replenishment Recommendations Generated!")

print("\nProducts Requiring Orders:", len(recommendations))
print("Total Recommended Units:", recommendations["Recommended_Order_Quantity"].sum())

print("\nTop 10 Recommendations:\n")

print(
    recommendations.sort_values(
        "Recommended_Order_Quantity", ascending=False
    ).head(10)[
        ["Product_ID", "Current_Stock", "Average_Daily_Demand",
         "Supplier_Lead_Time", "Inventory_Status",
         "Recommended_Order_Quantity"]
    ].to_string(index=False)
)
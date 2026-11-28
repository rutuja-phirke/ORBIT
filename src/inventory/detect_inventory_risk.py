import pandas as pd

sales = pd.read_csv("data/processed/processed_sales.csv")
inventory = pd.read_csv("data/processed/inventory.csv")

sales["Date"] = pd.to_datetime(sales["Date"])

recent_sales = sales.sort_values("Date").groupby("Product_ID").tail(30)

demand = recent_sales.groupby("Product_ID")["Quantity_Sold"].mean().reset_index()

demand = demand.rename(columns={"Quantity_Sold": "Average_Daily_Demand"})

inventory = inventory.merge(demand, on="Product_ID")

inventory["Safety_Stock"] = inventory["Average_Daily_Demand"] * 3

inventory["Reorder_Point"] = (
    inventory["Average_Daily_Demand"] * inventory["Supplier_Lead_Time"]
    + inventory["Safety_Stock"]
)

inventory["Days_of_Stock"] = (
    inventory["Current_Stock"] / inventory["Average_Daily_Demand"]
)

inventory["Inventory_Status"] = inventory.apply(
    lambda row: "Critical"
    if row["Current_Stock"] <= row["Average_Daily_Demand"] * row["Supplier_Lead_Time"]
    else "Reorder"
    if row["Current_Stock"] <= row["Reorder_Point"]
    else "Healthy",
    axis=1
)

inventory.to_csv("data/processed/inventory_risk.csv", index=False)

print("Inventory Risk Analysis Complete!")
print("\nStatus Counts:")
print(inventory["Inventory_Status"].value_counts())

print("\nCritical Products:", (inventory["Inventory_Status"] == "Critical").sum())
print("Reorder Products:", (inventory["Inventory_Status"] == "Reorder").sum())
print("Healthy Products:", (inventory["Inventory_Status"] == "Healthy").sum())

print("\nSample:\n", inventory.head())
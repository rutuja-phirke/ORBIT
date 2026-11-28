import pandas as pd

sales = pd.read_csv("data/raw/sales.csv")

sales["Date"] = pd.to_datetime(sales["Date"])

sales["Day"] = sales["Date"].dt.day
sales["Month"] = sales["Date"].dt.month
sales["Year"] = sales["Date"].dt.year
sales["DayOfWeek"] = sales["Date"].dt.day_of_week
sales["DayOfYear"] = sales["Date"].dt.day_of_year

sales["IsWeekend"] = (sales["DayOfWeek"] >= 5).astype(int)

sales = sales.sort_values(["Product_ID", "Date"])

sales["Lag_1"] = sales.groupby("Product_ID")["Quantity_Sold"].shift(1)
sales["Lag_7"] = sales.groupby("Product_ID")["Quantity_Sold"].shift(7)

sales["Rolling_7"] = sales.groupby("Product_ID")["Quantity_Sold"].transform(
    lambda x: x.shift(1).rolling(7).mean()
)

sales["Rolling_30"] = sales.groupby("Product_ID")["Quantity_Sold"].transform(
    lambda x: x.shift(1).rolling(30).mean()
)

sales.to_csv("data/processed/processed_sales.csv", index=False)

print("Preprocessing completed!")
print("\nDataset Shape:", sales.shape)
print("\nColumns:", sales.columns.tolist())
print("\nSample:\n", sales.head())
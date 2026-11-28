import pandas as pd

sales = pd.read_csv("data/processed/processed_sales.csv")

sales["Date"] = pd.to_datetime(sales["Date"])

sales = sales.dropna(subset=["Lag_1", "Lag_7", "Rolling_7", "Rolling_30"])

sales = sales.sort_values(["Date", "Product_ID"])

sales.to_csv("data/processed/forecasting_data.csv", index=False)

print("Forecasting dataset prepared!")
print("\nDataset Shape:", sales.shape)
print("\nMissing Values:", sales.isnull().sum().sum())
print("\nUnique Products:", sales["Product_ID"].nunique())
print("Unique Dates:", sales["Date"].nunique())
print("\nSample:\n", sales.head())
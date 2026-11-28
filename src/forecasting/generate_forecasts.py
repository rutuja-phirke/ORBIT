import pandas as pd
from sklearn.ensemble import RandomForestRegressor

sales = pd.read_csv("data/processed/forecasting_data.csv")

sales["Date"] = pd.to_datetime(sales["Date"])
sales["Product_ID"] = sales["Product_ID"].str.replace("P", "").astype(int)

sales = sales.sort_values("Date")

features = [
    "Product_ID",
    "Unit_Price",
    "Promotion",
    "Day",
    "Month",
    "DayOfWeek",
    "DayOfYear",
    "IsWeekend",
    "Lag_1",
    "Lag_7",
    "Rolling_7",
    "Rolling_30"
]

dates = sorted(sales["Date"].unique())
validation_dates = dates[-30:]

train = sales[sales["Date"] < validation_dates[0]]
validation = sales[sales["Date"].isin(validation_dates)]

model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(train[features], train["Quantity_Sold"])

validation["Predicted_Demand"] = model.predict(validation[features]).round().astype(int)

validation["Predicted_Demand"] = validation["Predicted_Demand"].clip(lower=0)

forecasts = validation[
    ["Date", "Product_ID", "Quantity_Sold", "Predicted_Demand"]
].copy()

forecasts["Product_ID"] = forecasts["Product_ID"].apply(
    lambda x: f"P{x:03d}"
)

forecasts = forecasts.rename(
    columns={"Quantity_Sold": "Actual_Demand"}
)

forecasts.to_csv(
    "data/processed/demand_forecasts.csv",
    index=False
)

print("Forecast generation completed!")
print("Total predictions:", len(forecasts))
print("Products:", forecasts["Product_ID"].nunique())
print("Forecast dates:", forecasts["Date"].nunique())
print("\nSample predictions:")
print(forecasts.head(10))
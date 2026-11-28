import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

sales = pd.read_csv("data/processed/forecasting_data.csv")

sales["Date"] = pd.to_datetime(sales["Date"])
sales["Product_ID"] = sales["Product_ID"].str.replace("P", "").astype(int)

sales = sales.sort_values("Date")

split_date = sales["Date"].sort_values().unique()[-30]

train = sales[sales["Date"] < split_date]
test = sales[sales["Date"] >= split_date]

baseline_predictions = test["Rolling_7"]

baseline_mae = mean_absolute_error(test["Quantity_Sold"], baseline_predictions)
baseline_rmse = root_mean_squared_error(test["Quantity_Sold"], baseline_predictions)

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

X_train = train[features]
y_train = train["Quantity_Sold"]

X_test = test[features]
y_test = test["Quantity_Sold"]

model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

rf_mae = mean_absolute_error(y_test, predictions)
rf_rmse = root_mean_squared_error(y_test, predictions)

results = pd.DataFrame({
    "Model": ["Moving Average", "Random Forest"],
    "MAE": [baseline_mae, rf_mae],
    "RMSE": [baseline_rmse, rf_rmse]
})

results["MAE"] = results["MAE"].round(2)
results["RMSE"] = results["RMSE"].round(2)

results.to_csv("data/processed/model_comparison.csv", index=False)

print("Model Comparison")
print(results.to_string(index=False))
print("\nComparison file saved!")
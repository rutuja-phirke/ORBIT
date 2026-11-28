import pandas as pd
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

sales = pd.read_csv("data/processed/forecasting_data.csv")

sales["Date"] = pd.to_datetime(sales["Date"])

sales = sales.sort_values("Date")

split_date = sales["Date"].sort_values().unique()[-30]

train = sales[sales["Date"] < split_date]
test = sales[sales["Date"] >= split_date]

test["Prediction"] = test["Rolling_7"]

mae = mean_absolute_error(test["Quantity_Sold"], test["Prediction"])
rmse = root_mean_squared_error(test["Quantity_Sold"], test["Prediction"])

print("Moving Average Baseline")
print("Training Records:", len(train))
print("Validation Records:", len(test))
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
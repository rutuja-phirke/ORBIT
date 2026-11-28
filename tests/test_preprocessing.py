import pandas as pd


def test_date_conversion():
    dates = pd.Series(["2025-01-01", "2025-01-02"])
    converted = pd.to_datetime(dates)

    assert pd.api.types.is_datetime64_any_dtype(converted)


def test_lag_feature_logic():
    sales = pd.Series([10, 20, 30, 40])

    lag = sales.shift(1)

    assert lag.iloc[1] == 10
    assert lag.iloc[2] == 20
    assert pd.isna(lag.iloc[0])


def test_rolling_feature_logic():
    sales = pd.Series([10, 20, 30, 40, 50])

    rolling = sales.shift(1).rolling(3).mean()

    assert rolling.iloc[3] == 20
    assert rolling.iloc[4] == 30


def test_forecasting_dataset_has_no_missing_values():
    sales = pd.read_csv("data/processed/forecasting_data.csv")

    assert sales.isnull().sum().sum() == 0


def test_forecasting_dataset_contains_products():
    sales = pd.read_csv("data/processed/forecasting_data.csv")

    assert sales["Product_ID"].nunique() == 200


def test_forecasting_dataset_has_expected_records():
    sales = pd.read_csv("data/processed/forecasting_data.csv")

    assert len(sales) == 44000
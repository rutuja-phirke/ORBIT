import pandas as pd


def test_forecast_file_exists_and_has_6000_records():
    forecasts = pd.read_csv("data/processed/demand_forecasts.csv")

    assert len(forecasts) == 6000


def test_forecasts_contain_200_products():
    forecasts = pd.read_csv("data/processed/demand_forecasts.csv")

    assert forecasts["Product_ID"].nunique() == 200


def test_forecasts_have_no_missing_values():
    forecasts = pd.read_csv("data/processed/demand_forecasts.csv")

    assert forecasts.isnull().sum().sum() == 0


def test_predictions_are_non_negative():
    forecasts = pd.read_csv("data/processed/demand_forecasts.csv")

    assert (forecasts["Predicted_Demand"] >= 0).all()


def test_ml_recommendations_contain_200_products():
    recommendations = pd.read_csv(
        "data/processed/ml_replenishment_recommendations.csv"
    )

    assert len(recommendations) == 200


def test_recommended_quantities_are_non_negative():
    recommendations = pd.read_csv(
        "data/processed/ml_replenishment_recommendations.csv"
    )

    assert (recommendations["Recommended_Order_Quantity"] >= 0).all()


def test_ml_recommendations_have_no_missing_values():
    recommendations = pd.read_csv(
        "data/processed/ml_replenishment_recommendations.csv"
    )

    assert recommendations.isnull().sum().sum() == 0

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed"

st.set_page_config(page_title="ORBIT | Forecast & Inventory", layout="wide")

st.title("🔮 Forecast & Inventory")
st.caption("Demand prediction, inventory risk analysis and replenishment intelligence.")

def load_csv(filename):
    path = DATA_DIR / filename
    if path.exists():
        return pd.read_csv(path)
    return None

forecasts = load_csv("demand_forecasts.csv")
inventory = load_csv("inventory.csv")
risk = load_csv("inventory_risk.csv")
recommendations = load_csv("replenishment_recommendations.csv")
ml_recommendations = load_csv("ml_replenishment_recommendations.csv")

if inventory is None:
    st.error("Inventory dataset not found.")
    st.stop()

if forecasts is None:
    st.warning("Demand forecasts dataset not found.")

if risk is None:
    st.warning("Inventory risk dataset not found.")

if recommendations is None and ml_recommendations is None:
    st.warning("Replenishment recommendation dataset not found.")

st.divider()

if risk is not None:
    risk_column = next(
        (col for col in risk.columns if col.lower() in ["risk_level", "inventory_status", "status", "risk"]),
        None
    )

    if risk_column:
        risk_counts = risk[risk_column].value_counts()

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Products", len(inventory))

        c2.metric(
            "Critical Products",
            int(risk_counts.get("Critical", 0))
        )

        c3.metric(
            "Reorder Products",
            int(risk_counts.get("Reorder", 0))
        )

        c4.metric(
            "Healthy Products",
            int(risk_counts.get("Healthy", 0))
        )

        st.subheader("Inventory Risk Distribution")

        fig = px.pie(
            values=risk_counts.values,
            names=risk_counts.index,
            hole=0.55
        )

        st.plotly_chart(fig, use_container_width=True)

st.divider()

if forecasts is not None:

    st.subheader("Demand Forecast Analysis")

    forecast_product_column = next(
        (col for col in forecasts.columns if col.lower() in ["product_id", "product"]),
        None
    )

    forecast_column = next(
        (col for col in forecasts.columns if "forecast" in col.lower() and "demand" in col.lower()),
        None
    )

    if forecast_column is None:
        forecast_column = next(
            (col for col in forecasts.columns if "prediction" in col.lower()),
            None
        )

    if forecast_column is None:
        forecast_column = next(
            (col for col in forecasts.columns if col.lower() in ["predicted_demand", "predicted_quantity"]),
            None
        )

    if forecast_product_column and forecast_column:

        forecast_summary = (
            forecasts.groupby(forecast_product_column)[forecast_column]
            .mean()
            .reset_index()
            .sort_values(forecast_column, ascending=False)
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Top 10 products by forecasted demand**")

            fig = px.bar(
                forecast_summary.head(10),
                x=forecast_product_column,
                y=forecast_column
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("**Forecast distribution**")

            fig = px.histogram(
                forecast_summary,
                x=forecast_column,
                nbins=30
            )

            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            forecast_summary,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Forecast column structure needs to be mapped.")

st.divider()

st.subheader("Inventory Risk Analysis")

if risk is not None:

    st.dataframe(
        risk,
        use_container_width=True,
        hide_index=True
    )

    numeric_columns = risk.select_dtypes(include="number").columns.tolist()

    product_column = next(
        (col for col in risk.columns if col.lower() in ["product_id", "product"]),
        None
    )

    risk_column = next(
        (col for col in risk.columns if col.lower() in ["risk_level", "inventory_status", "status", "risk"]),
        None
    )

    if product_column and risk_column:

        st.markdown("**Product Risk Classification**")

        st.dataframe(
            risk[[product_column, risk_column]],
            use_container_width=True,
            hide_index=True
        )

else:
    st.info("Risk classification file could not be located.")

st.divider()

st.subheader("Replenishment Recommendations")

recommendation_data = ml_recommendations if ml_recommendations is not None else recommendations

if recommendation_data is not None:

    st.dataframe(
        recommendation_data,
        use_container_width=True,
        hide_index=True
    )

    numeric_columns = recommendation_data.select_dtypes(include="number").columns.tolist()

    quantity_column = next(
        (col for col in numeric_columns if "recommend" in col.lower() and "quantity" in col.lower()),
        None
    )

    if quantity_column is None:
        quantity_column = next(
            (col for col in numeric_columns if "order" in col.lower() and "quantity" in col.lower()),
            None
        )

    product_column = next(
        (col for col in recommendation_data.columns if col.lower() in ["product_id", "product"]),
        None
    )

    if quantity_column and product_column:

        order_data = recommendation_data[
            recommendation_data[quantity_column] > 0
        ].sort_values(quantity_column, ascending=False)

        st.markdown("**Products requiring replenishment**")

        fig = px.bar(
            order_data.head(20),
            x=product_column,
            y=quantity_column
        )

        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Replenishment recommendation data could not be located.")

st.divider()

st.subheader("Inventory Dataset")

st.dataframe(
    inventory,
    use_container_width=True,
    hide_index=True
)

st.caption("ORBIT | Operational Resource & Business Intelligence Twin")

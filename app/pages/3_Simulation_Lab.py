
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed"

st.set_page_config(page_title="ORBIT | Simulation Lab", layout="wide")

st.title("🧪 Simulation Lab")
st.caption("Explore operational scenarios and estimate their impact on inventory performance.")

path = DATA_DIR / "multi_product_simulation_results.csv"

if not path.exists():
    st.error("Simulation results dataset not found.")
    st.stop()

data = pd.read_csv(path)

st.divider()

st.subheader("Scenario Configuration")

col1, col2 = st.columns(2)

with col1:
    scenario = st.selectbox(
        "Select Scenario",
        ["Baseline", "Demand Spike", "Supplier Delay", "Combined Stress"]
    )

with col2:
    demand_multiplier = 1.0
    delay_days = 0

    if scenario in ["Demand Spike", "Combined Stress"]:
        demand_multiplier = st.slider(
            "Demand increase multiplier",
            min_value=1.0,
            max_value=2.0,
            value=1.5,
            step=0.1
        )

    if scenario in ["Supplier Delay", "Combined Stress"]:
        delay_days = st.slider(
            "Additional supplier delay (days)",
            min_value=1,
            max_value=15,
            value=5
        )

st.info(
    "This page currently provides scenario sensitivity estimates based on "
    "the completed simulation results. It does not rerun the SimPy engine."
)

st.divider()

total_demand = data["Total_Demand"].sum()
fulfilled = data["Sales_Fulfilled"].sum()
lost_sales = data["Lost_Sales"].sum()
orders = data["Total_Orders"].sum()

baseline_service = fulfilled / total_demand * 100 if total_demand else 0
baseline_stockout = lost_sales / total_demand * 100 if total_demand else 0

average_inventory = (
    data["Average_Inventory"].mean()
    if "Average_Inventory" in data.columns
    else 0
)

pending_orders = (
    data["Pending_Order_Count"].sum()
    if "Pending_Order_Count" in data.columns
    else 0
)

pending_units = (
    data["Pending_Order_Units"].sum()
    if "Pending_Order_Units" in data.columns
    else 0
)

estimated_demand = total_demand * demand_multiplier
estimated_fulfilled = min(fulfilled, estimated_demand)
estimated_lost_sales = max(0, estimated_demand - estimated_fulfilled)

if scenario == "Baseline":
    estimated_demand = total_demand
    estimated_fulfilled = fulfilled
    estimated_lost_sales = lost_sales

elif scenario == "Supplier Delay":
    estimated_demand = total_demand
    estimated_fulfilled = max(0, fulfilled - (delay_days * average_inventory * 0.05))
    estimated_lost_sales = max(0, estimated_demand - estimated_fulfilled)

elif scenario == "Combined Stress":
    estimated_fulfilled = max(
        0,
        fulfilled - (delay_days * average_inventory * 0.05)
    )
    estimated_lost_sales = max(0, estimated_demand - estimated_fulfilled)

estimated_service = (
    estimated_fulfilled / estimated_demand * 100
    if estimated_demand
    else 0
)

estimated_stockout = (
    estimated_lost_sales / estimated_demand * 100
    if estimated_demand
    else 0
)

st.subheader("Scenario Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Estimated Demand",
    f"{estimated_demand:,.0f}"
)

c2.metric(
    "Estimated Fulfilled",
    f"{estimated_fulfilled:,.0f}"
)

c3.metric(
    "Estimated Lost Sales",
    f"{estimated_lost_sales:,.0f}",
    delta=f"{estimated_lost_sales - lost_sales:,.0f} vs baseline"
)

c4.metric(
    "Estimated Service Level",
    f"{estimated_service:.2f}%",
    delta=f"{estimated_service - baseline_service:.2f}% vs baseline"
)

c5, c6, c7, c8 = st.columns(4)

c5.metric("Baseline Service Level", f"{baseline_service:.2f}%")
c6.metric("Estimated Stockout Rate", f"{estimated_stockout:.2f}%")
c7.metric("Baseline Orders", f"{orders:,.0f}")
c8.metric("Pending Orders", f"{pending_orders:,.0f}")

st.divider()

st.subheader("Scenario vs Baseline")

comparison = pd.DataFrame({
    "Metric": ["Demand", "Fulfilled", "Lost Sales"],
    "Baseline": [total_demand, fulfilled, lost_sales],
    "Scenario Estimate": [
        estimated_demand,
        estimated_fulfilled,
        estimated_lost_sales
    ]
})

comparison_long = comparison.melt(
    id_vars="Metric",
    var_name="Scenario Type",
    value_name="Quantity"
)

fig = px.bar(
    comparison_long,
    x="Metric",
    y="Quantity",
    color="Scenario Type",
    barmode="group"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Warehouse Impact")

if "Warehouse_ID" in data.columns:

    warehouse_columns = [
        "Warehouse_ID",
        "Total_Demand",
        "Sales_Fulfilled",
        "Lost_Sales",
        "Service_Level"
    ]

    available_columns = [
        col for col in warehouse_columns if col in data.columns
    ]

    warehouse_data = data[available_columns].copy()

    if "Service_Level" in warehouse_data.columns:

        fig = px.bar(
            warehouse_data,
            x="Warehouse_ID",
            y="Service_Level",
            title="Baseline Warehouse Service Level"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        warehouse_data,
        use_container_width=True,
        hide_index=True
    )

st.divider()

st.subheader("Scenario Details")

scenario_details = pd.DataFrame({
    "Parameter": [
        "Selected Scenario",
        "Demand Multiplier",
        "Additional Supplier Delay",
        "Baseline Demand",
        "Baseline Fulfilled Sales",
        "Baseline Lost Sales",
        "Baseline Service Level",
        "Estimated Demand",
        "Estimated Fulfilled Sales",
        "Estimated Lost Sales",
        "Estimated Service Level"
    ],
    "Value": [
        scenario,
        f"{demand_multiplier:.1f}x",
        f"{delay_days} days",
        f"{total_demand:,.0f}",
        f"{fulfilled:,.0f}",
        f"{lost_sales:,.0f}",
        f"{baseline_service:.2f}%",
        f"{estimated_demand:,.0f}",
        f"{estimated_fulfilled:,.0f}",
        f"{estimated_lost_sales:,.0f}",
        f"{estimated_service:.2f}%"
    ]
})

st.dataframe(
    scenario_details,
    use_container_width=True,
    hide_index=True
)

st.divider()

st.caption(
    "ORBIT | Operational Resource & Business Intelligence Twin | "
    "Scenario sensitivity estimates are illustrative and not a full simulation rerun."
)

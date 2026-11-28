from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_FILE = PROJECT_ROOT / "data" / "processed" / "multi_product_simulation_results.csv"


st.set_page_config(
    page_title="ORBIT | Operations Center",
    page_icon="🌐",
    layout="wide"
)


st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

[data-testid="stSidebar"] {
    background-color: #101c36;
}

[data-testid="stSidebar"] * {
    color: #e8edf7 !important;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border: 1px solid #e4eaf2;
    border-radius: 14px;
    box-shadow: 0px 3px 12px rgba(20, 40, 80, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748b;
}

[data-testid="stMetricValue"] {
    color: #10213d;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #10213d;
}

div[data-testid="stPlotlyChart"] {
    background-color: white;
    border-radius: 14px;
    padding: 10px;
    border: 1px solid #e4eaf2;
}

[data-testid="stDataFrame"] {
    border-radius: 12px;
}

.orbit-header {
    background: linear-gradient(135deg, #10213d, #1d3762);
    padding: 28px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}

.orbit-header h1 {
    color: white;
    margin-bottom: 5px;
}

.orbit-header p {
    color: #d4deee;
    margin-bottom: 0;
}

.section-label {
    color: #64748b;
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
}

</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_simulation_data():
    return pd.read_csv(RESULTS_FILE)


results = load_simulation_data()


total_demand = results["Total_Demand"].sum()
total_fulfilled = results["Sales_Fulfilled"].sum()
total_lost_sales = results["Lost_Sales"].sum()
total_orders = results["Total_Orders"].sum()
total_pending_orders = results["Pending_Order_Count"].sum()
total_pending_units = results["Pending_Order_Units"].sum()

service_level = (
    total_fulfilled / total_demand * 100
    if total_demand else 0
)

stockout_rate = (
    total_lost_sales / total_demand * 100
    if total_demand else 0
)

average_inventory = results["Average_Inventory"].mean()


warehouse_metrics = results.groupby("Warehouse_ID").agg(
    Total_Demand=("Total_Demand", "sum"),
    Sales_Fulfilled=("Sales_Fulfilled", "sum"),
    Lost_Sales=("Lost_Sales", "sum"),
    Total_Orders=("Total_Orders", "sum"),
    Average_Inventory=("Average_Inventory", "mean")
).reset_index()


warehouse_metrics["Service_Level"] = (
    warehouse_metrics["Sales_Fulfilled"]
    / warehouse_metrics["Total_Demand"]
    * 100
)


warehouse_metrics["Stockout_Rate"] = (
    warehouse_metrics["Lost_Sales"]
    / warehouse_metrics["Total_Demand"]
    * 100
)


with st.sidebar:

    st.markdown("# 🌐 ORBIT")

    st.caption("BUSINESS INTELLIGENCE TWIN")

    st.divider()

    st.markdown("### Navigation")

    st.markdown("📊 Operations Center")

    st.markdown("🔮 Forecast & Inventory")

    st.markdown("🧪 Simulation Lab")

    st.markdown("📈 Strategy Benchmarking")

    st.divider()

    st.markdown("### Simulation")

    st.markdown("🟢 Simulation data loaded")

    st.markdown("📅 30-day simulation")

    st.markdown("📦 200 products")

    st.markdown("🏭 3 warehouses")

    st.divider()

    st.caption("ORBIT v1.0")


st.markdown("""
<div class="orbit-header">
    <h1>🌐 ORBIT Operations Center</h1>
    <p>Operational Resource & Business Intelligence Twin</p>
    <p>Monitor simulated retail operations, inventory and replenishment.</p>
</div>
""", unsafe_allow_html=True)


st.markdown('<p class="section-label">Operational Overview</p>', unsafe_allow_html=True)


col1, col2, col3, col4 = st.columns(4)


col1.metric("Service Level", f"{service_level:.2f}%")

col2.metric("Lost Sales", f"{total_lost_sales:,.0f}")

col3.metric("Total Orders", f"{total_orders:,.0f}")

col4.metric("Average Inventory", f"{average_inventory:,.2f}")


col5, col6, col7, col8 = st.columns(4)


col5.metric("Total Demand", f"{total_demand:,.0f}")

col6.metric("Stockout Rate", f"{stockout_rate:.2f}%")

col7.metric("Pending Orders", f"{total_pending_orders:,.0f}")

col8.metric("Pending Units", f"{total_pending_units:,.0f}")


st.divider()


st.markdown('<p class="section-label">Warehouse Intelligence</p>', unsafe_allow_html=True)


col1, col2 = st.columns(2)


with col1:

    fig = px.bar(
        warehouse_metrics,
        x="Warehouse_ID",
        y="Service_Level",
        title="Service Level by Warehouse",
        labels={
            "Warehouse_ID": "Warehouse",
            "Service_Level": "Service Level (%)"
        },
        text_auto=".2f"
    )

    fig.update_layout(
        yaxis_range=[0, 100],
        template="plotly_white",
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)


with col2:

    fig = px.bar(
        warehouse_metrics,
        x="Warehouse_ID",
        y="Lost_Sales",
        title="Lost Sales by Warehouse",
        labels={
            "Warehouse_ID": "Warehouse",
            "Lost_Sales": "Lost Sales (Units)"
        },
        text_auto=True
    )

    fig.update_layout(
        template="plotly_white",
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)


st.subheader("Warehouse Performance Summary")


st.dataframe(
    warehouse_metrics.round(2),
    use_container_width=True,
    hide_index=True
)


st.divider()


st.markdown('<p class="section-label">Inventory Intelligence</p>', unsafe_allow_html=True)


top_products = results.sort_values(
    by="Lost_Sales",
    ascending=False
).head(10)


fig = px.bar(
    top_products,
    x="Product_ID",
    y="Lost_Sales",
    color="Warehouse_ID",
    title="Top 10 Products by Lost Sales",
    labels={
        "Product_ID": "Product",
        "Lost_Sales": "Lost Sales (Units)",
        "Warehouse_ID": "Warehouse"
    }
)


fig.update_layout(
    template="plotly_white",
    height=450
)


st.plotly_chart(fig, use_container_width=True)


st.subheader("High-Risk Product Details")


st.dataframe(
    top_products,
    use_container_width=True,
    hide_index=True
)


st.divider()


st.markdown('<p class="section-label">Supplier Intelligence</p>', unsafe_allow_html=True)


if "Average_Pending_Lead_Time" in results.columns:

    pending_products = results[
        results["Pending_Order_Count"] > 0
    ].sort_values(
        by="Average_Pending_Lead_Time",
        ascending=False
    )

    st.subheader("Pending Supplier Deliveries")

    st.dataframe(
        pending_products[
            [
                "Product_ID",
                "Warehouse_ID",
                "Pending_Order_Count",
                "Pending_Order_Units",
                "Average_Pending_Lead_Time",
                "Earliest_Pending_Arrival_Day"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("Pending delivery lead-time data is unavailable.")


st.divider()


st.caption(
    "ORBIT | Inventory Simulation & Decision Intelligence Platform"
)
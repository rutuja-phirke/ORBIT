
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="ORBIT | Strategy Benchmarking", layout="wide")

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "data" / "processed" / "benchmark_final_comparison.csv"

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071426, #0A1930);
    color: #E6EDF7;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
h1, h2, h3, p, label {
    color: #E6EDF7 !important;
}
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #14253D, #172B45);
    border: 1px solid #293E59;
    padding: 20px;
    border-radius: 18px;
}
[data-testid="stMetricLabel"] {
    color: #A9BCD4 !important;
}
[data-testid="stMetricValue"] {
    color: #EAF4FF !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="
background:linear-gradient(120deg,#142F55,#31265C);
padding:35px;
border-radius:24px;
border:1px solid #334C70;
margin-bottom:25px;">
<h1 style="font-size:38px;margin-bottom:8px;">📊 ORBIT Strategy Benchmarking</h1>
<p style="font-size:17px;color:#C6D5EA !important;">
Operational Resource & Business Intelligence Twin
</p>
<p style="font-size:15px;color:#AFC4E0 !important;">
Compare inventory strategies, evaluate operational performance and identify smarter decisions.
</p>
</div>
""", unsafe_allow_html=True)

if not DATA_FILE.exists():
    st.error(f"Benchmark dataset not found: {DATA_FILE}")
    st.stop()

df = pd.read_csv(DATA_FILE)

st.markdown("## ⚖️ Strategy Performance Analysis")
st.caption("Benchmark source: benchmark_final_comparison.csv")

strategies = df["Strategy"].dropna().unique().tolist()

selected_strategies = st.multiselect(
    "Select strategies",
    strategies,
    default=strategies
)

filtered = df[df["Strategy"].isin(selected_strategies)].copy()

if filtered.empty:
    st.warning("Select at least one strategy.")
    st.stop()

st.markdown("---")
st.markdown("## 📌 Benchmark Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Average Service Level",
    f"{filtered['Mean_Service_Level'].mean():.2f}%"
)

c2.metric(
    "Average Lost Sales",
    f"{filtered['Mean_Lost_Sales'].mean():,.2f}"
)

c3.metric(
    "Average Inventory",
    f"{filtered['Mean_Average_Inventory'].mean():,.2f}"
)

c4.metric(
    "Average Orders",
    f"{filtered['Mean_Orders'].mean():,.2f}"
)

st.markdown("---")

tabs = st.tabs([
    "Performance",
    "Operational Metrics",
    "Detailed Data",
    "Insights"
])

with tabs[0]:
    st.markdown("### 📈 Service Level Comparison")

    fig = px.bar(
        filtered,
        x="Strategy",
        y="Mean_Service_Level",
        color="Strategy",
        text="Mean_Service_Level",
        title="Average Service Level by Strategy",
        labels={"Mean_Service_Level": "Service Level (%)"}
    )

    fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0A1930",
        plot_bgcolor="#0A1930",
        height=450,
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### 📦 Lost Sales Comparison")

    fig = px.bar(
        filtered,
        x="Strategy",
        y="Mean_Lost_Sales",
        color="Strategy",
        text="Mean_Lost_Sales",
        title="Average Lost Sales by Strategy"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0A1930",
        plot_bgcolor="#0A1930",
        height=450,
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

with tabs[1]:
    st.markdown("### 📊 Inventory & Order Metrics")

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            filtered,
            x="Strategy",
            y="Mean_Average_Inventory",
            color="Strategy",
            title="Average Inventory by Strategy"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0A1930",
            plot_bgcolor="#0A1930",
            height=420,
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.bar(
            filtered,
            x="Strategy",
            y="Mean_Orders",
            color="Strategy",
            title="Average Orders by Strategy"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0A1930",
            plot_bgcolor="#0A1930",
            height=420,
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

with tabs[2]:
    st.markdown("### 📋 Benchmark Comparison Table")

    display_df = filtered.copy()

    display_df.columns = [
        "Strategy",
        "Average Lost Sales",
        "Average Service Level (%)",
        "Average Inventory",
        "Average Orders",
        "Service Level Std. Dev."
    ]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download Benchmark Results",
        data=csv,
        file_name="orbit_benchmark_results.csv",
        mime="text/csv"
    )

with tabs[3]:
    st.markdown("### 🧠 Automated Insights")

    best_service = filtered.loc[
        filtered["Mean_Service_Level"].idxmax()
    ]

    lowest_lost = filtered.loc[
        filtered["Mean_Lost_Sales"].idxmin()
    ]

    lowest_inventory = filtered.loc[
        filtered["Mean_Average_Inventory"].idxmin()
    ]

    st.success(
        f"🏆 Highest service level: {best_service['Strategy']} "
        f"({best_service['Mean_Service_Level']:.2f}%)"
    )

    st.success(
        f"📦 Lowest lost sales: {lowest_lost['Strategy']} "
        f"({lowest_lost['Mean_Lost_Sales']:.2f})"
    )

    st.info(
        f"📉 Lowest average inventory: {lowest_inventory['Strategy']} "
        f"({lowest_inventory['Mean_Average_Inventory']:.2f})"
    )

    st.markdown("#### Strategy Summary")

    for _, row in filtered.iterrows():
        st.markdown(
            f"""
            **{row['Strategy']}**

            - Service Level: {row['Mean_Service_Level']:.2f}%
            - Lost Sales: {row['Mean_Lost_Sales']:.2f}
            - Average Inventory: {row['Mean_Average_Inventory']:.2f}
            - Orders: {row['Mean_Orders']:.2f}
            """
        )

st.markdown("---")

st.markdown("""
<div style="text-align:center;padding:20px;color:#8197B5;">
ORBIT | Operational Resource & Business Intelligence Twin
</div>
""", unsafe_allow_html=True)

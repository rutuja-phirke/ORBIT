
import simpy
import pandas as pd
import numpy as np
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from config.simulation_config import (
    SIMULATION_DAYS,
    SAFETY_STOCK_MULTIPLIER,
    REVIEW_PERIOD_DAYS,
    RANDOM_SEED
)

np.random.seed(RANDOM_SEED)

sales = pd.read_csv("data/processed/processed_sales.csv")
inventory = pd.read_csv("data/processed/inventory.csv")
forecasts = pd.read_csv("data/processed/demand_forecasts.csv")

sales["Date"] = pd.to_datetime(sales["Date"])
forecasts["Date"] = pd.to_datetime(forecasts["Date"])

simulation_dates = sorted(sales["Date"].unique())[-SIMULATION_DAYS:]
sales = sales[sales["Date"].isin(simulation_dates)]

forecast_daily = (
    forecasts.groupby("Product_ID")["Predicted_Demand"]
    .mean()
    .reset_index()
)

inventory = inventory.merge(
    forecast_daily,
    on="Product_ID",
    how="left"
)

inventory["Predicted_Demand"] = inventory["Predicted_Demand"].fillna(0)

sales_by_product = sales.groupby("Product_ID")

results = []

for _, item in inventory.iterrows():

    product_id = item["Product_ID"]
    warehouse_id = item["Warehouse_ID"]
    stock = int(item["Current_Stock"])
    lead_time = int(item["Supplier_Lead_Time"])
    forecast_demand = float(item["Predicted_Demand"])

    product_sales = sales_by_product.get_group(product_id)
    product_sales = product_sales.sort_values("Date")

    daily_demands = product_sales["Quantity_Sold"].tolist()

    env = simpy.Environment()

    state = {
        "stock": stock,
        "fulfilled": 0,
        "lost": 0,
        "stockout_days": 0,
        "orders": 0,
        "inventory_sum": 0,
        "pending_orders": []
    }

    def delivery_process(env, state, order):

        yield env.timeout(order["lead_time"])

        state["stock"] += order["quantity"]

        state["pending_orders"].remove(order)

    def inventory_process(
        env,
        state,
        daily_demands,
        lead_time,
        forecast_demand
    ):

        for demand in daily_demands:

            fulfilled = min(state["stock"], int(demand))
            lost = int(demand) - fulfilled

            state["stock"] -= fulfilled
            state["fulfilled"] += fulfilled
            state["lost"] += lost

            if lost > 0:
                state["stockout_days"] += 1

            state["inventory_sum"] += state["stock"]

            inventory_position = state["stock"] + sum(
                order["quantity"]
                for order in state["pending_orders"]
            )

            reorder_threshold = (
                forecast_demand * lead_time
                + forecast_demand * SAFETY_STOCK_MULTIPLIER
            )

            reorder_target = (
                forecast_demand * lead_time
                + forecast_demand * SAFETY_STOCK_MULTIPLIER
                + forecast_demand * REVIEW_PERIOD_DAYS
            )

            if inventory_position <= reorder_threshold:

                order_quantity = max(
                    0,
                    round(reorder_target - inventory_position)
                )

                if order_quantity > 0:

                    order = {
                        "quantity": order_quantity,
                        "lead_time": lead_time,
                        "arrival_day": env.now + lead_time
                    }

                    state["pending_orders"].append(order)
                    state["orders"] += 1

                    env.process(
                        delivery_process(env, state, order)
                    )

            yield env.timeout(1)

    env.process(
        inventory_process(
            env,
            state,
            daily_demands,
            lead_time,
            forecast_demand
        )
    )

    env.run(until=SIMULATION_DAYS)

    pending_order_count = len(state["pending_orders"])

    pending_order_units = sum(
        order["quantity"]
        for order in state["pending_orders"]
    )

    pending_remaining_days = [
        max(0, order["arrival_day"] - SIMULATION_DAYS)
        for order in state["pending_orders"]
    ]

    total_pending_remaining_days = sum(pending_remaining_days)

    average_pending_lead_time = (
        np.mean(pending_remaining_days)
        if pending_remaining_days
        else 0
    )

    earliest_pending_arrival_day = (
        min(order["arrival_day"] for order in state["pending_orders"])
        if state["pending_orders"]
        else 0
    )

    total_demand = sum(daily_demands)

    service_level = (
        state["fulfilled"] / total_demand * 100
        if total_demand > 0
        else 100
    )

    results.append({
        "Product_ID": product_id,
        "Warehouse_ID": warehouse_id,
        "Initial_Stock": stock,
        "Final_Stock": state["stock"],
        "Total_Demand": total_demand,
        "Sales_Fulfilled": state["fulfilled"],
        "Lost_Sales": state["lost"],
        "Stockout_Days": state["stockout_days"],
        "Total_Orders": state["orders"],
        "Pending_Order_Count": pending_order_count,
        "Pending_Order_Units": pending_order_units,
        "Earliest_Pending_Arrival_Day": earliest_pending_arrival_day,
        "Total_Pending_Remaining_Days": total_pending_remaining_days,
        "Average_Pending_Lead_Time": average_pending_lead_time,
        "Average_Inventory": state["inventory_sum"] / len(daily_demands),
        "Service_Level": service_level
    })

results = pd.DataFrame(results)

results.to_csv(
    "data/processed/multi_product_simulation_results.csv",
    index=False
)

overall_service_level = (
    results["Sales_Fulfilled"].sum()
    / results["Total_Demand"].sum()
    * 100
)

print("Event-driven multi-product simulation completed!")
print("Simulation duration:", SIMULATION_DAYS, "days")
print("Products simulated:", len(results))
print("Warehouses:", results["Warehouse_ID"].nunique())
print("Total demand:", results["Total_Demand"].sum())
print("Total fulfilled:", results["Sales_Fulfilled"].sum())
print("Total lost sales:", results["Lost_Sales"].sum())
print("Total orders:", results["Total_Orders"].sum())
print("Pending orders:", results["Pending_Order_Count"].sum())
print("Pending order units:", results["Pending_Order_Units"].sum())
print("Total pending remaining days:", results["Total_Pending_Remaining_Days"].sum())
print("Average pending lead time:", round(results["Average_Pending_Lead_Time"].mean(), 2))
print("Overall service level:", round(overall_service_level, 2))
print("Average product service level:", round(results["Service_Level"].mean(), 2))

print("\nWarehouse performance:")

warehouse_summary = results.groupby("Warehouse_ID")[
    [
        "Total_Demand",
        "Sales_Fulfilled",
        "Lost_Sales",
        "Total_Orders",
        "Pending_Order_Count",
        "Pending_Order_Units",
        "Total_Pending_Remaining_Days"
    ]
].sum()

warehouse_summary["Service_Level"] = (
    warehouse_summary["Sales_Fulfilled"]
    / warehouse_summary["Total_Demand"]
    * 100
)

print(warehouse_summary.round(2))

print("\nTop 10 products with highest lost sales:")

print(
    results.sort_values("Lost_Sales", ascending=False)[
        [
            "Product_ID",
            "Warehouse_ID",
            "Total_Demand",
            "Lost_Sales",
            "Pending_Order_Units",
            "Average_Pending_Lead_Time",
            "Service_Level"
        ]
    ].head(10)
)

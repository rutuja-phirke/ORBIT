import pandas as pd
import simpy
import numpy as np

sales = pd.read_csv("data/processed/processed_sales.csv")
inventory = pd.read_csv("data/processed/inventory.csv")

sales["Date"] = pd.to_datetime(sales["Date"])

simulation_dates = sorted(sales["Date"].unique())[-30:]
sales = sales[sales["Date"].isin(simulation_dates)]

demand_data = sales.groupby(["Date", "Product_ID"])["Quantity_Sold"].sum().reset_index()

results = []

for _, product in inventory.iterrows():

    product_id = product["Product_ID"]
    initial_stock = int(product["Current_Stock"])
    lead_time = int(product["Supplier_Lead_Time"])
    warehouse_id = product["Warehouse_ID"]

    product_demand = demand_data[
        demand_data["Product_ID"] == product_id
    ].sort_values("Date")

    env = simpy.Environment()

    state = {
        "stock": initial_stock,
        "lost_sales": 0,
        "fulfilled": 0,
        "total_demand": 0,
        "stockout_days": 0,
        "orders": 0,
        "inventory_sum": 0
    }

    demand_values = product_demand["Quantity_Sold"].tolist()

    def delivery_process(env, state, quantity, lead_time):
        yield env.timeout(lead_time)
        state["stock"] += quantity

    def product_process(env, state, demand_values, lead_time):

        for demand in demand_values:

            state["total_demand"] += int(demand)

            fulfilled = min(state["stock"], int(demand))
            lost = int(demand) - fulfilled

            state["stock"] -= fulfilled

            state["fulfilled"] += fulfilled
            state["lost_sales"] += lost

            if lost > 0:
                state["stockout_days"] += 1

            state["inventory_sum"] += state["stock"]

            if state["stock"] <= max(1, demand * 2):
                order_quantity = max(100, int(demand * 7))

                state["orders"] += 1

                env.process(
                    delivery_process(
                        env,
                        state,
                        order_quantity,
                        lead_time
                    )
                )

            yield env.timeout(1)

    env.process(product_process(env, state, demand_values, lead_time))
    env.run()

    service_level = (
        state["fulfilled"] / state["total_demand"] * 100
        if state["total_demand"] > 0
        else 0
    )

    average_inventory = (
        state["inventory_sum"] / len(demand_values)
        if demand_values
        else 0
    )

    results.append({
        "Product_ID": product_id,
        "Warehouse_ID": warehouse_id,
        "Initial_Stock": initial_stock,
        "Final_Stock": state["stock"],
        "Total_Demand": state["total_demand"],
        "Sales_Fulfilled": state["fulfilled"],
        "Lost_Sales": state["lost_sales"],
        "Stockout_Days": state["stockout_days"],
        "Total_Orders": state["orders"],
        "Average_Inventory": round(average_inventory, 2),
        "Service_Level": round(service_level, 2)
    })

results = pd.DataFrame(results)

results.to_csv(
    "data/processed/multi_product_simulation_results.csv",
    index=False
)

print("Multi-product simulation completed!")
print("Products simulated:", len(results))
print("Warehouses:", results["Warehouse_ID"].nunique())
print("Total demand:", results["Total_Demand"].sum())
print("Total fulfilled:", results["Sales_Fulfilled"].sum())
print("Total lost sales:", results["Lost_Sales"].sum())
print("Total orders:", results["Total_Orders"].sum())
print("Average service level:", round(results["Service_Level"].mean(), 2))
print("\nWarehouse performance:")
print(
    results.groupby("Warehouse_ID")[
        ["Total_Demand", "Sales_Fulfilled", "Lost_Sales", "Total_Orders"]
    ].sum()
)
print("\nTop 10 products with highest lost sales:")
print(
    results.sort_values("Lost_Sales", ascending=False)
    [["Product_ID", "Warehouse_ID", "Total_Demand", "Lost_Sales", "Service_Level"]]
    .head(10)
)
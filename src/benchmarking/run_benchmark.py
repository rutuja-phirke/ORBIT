import pandas as pd
import simpy
import numpy as np

sales = pd.read_csv("data/raw/sales.csv")
inventory_data = pd.read_csv("data/processed/inventory.csv")

sales["Date"] = pd.to_datetime(sales["Date"])

product_id = "P001"

product_sales = sales[sales["Product_ID"] == product_id].sort_values("Date").tail(30)

initial_stock = inventory_data.loc[
    inventory_data["Product_ID"] == product_id, "Current_Stock"
].iloc[0]

base_lead_time = inventory_data.loc[
    inventory_data["Product_ID"] == product_id, "Supplier_Lead_Time"
].iloc[0]

average_demand = product_sales["Quantity_Sold"].mean()

safety_stock = average_demand * 3
fixed_order_quantity = round(average_demand * 14)

strategies = [
    "Fixed Replenishment",
    "Reorder Point",
    "Forecast-Based"
]

benchmark_results = []

for run in range(30):

    np.random.seed(run + 42)

    demand_variation = np.random.normal(1, 0.10, 30)
    run_demand = np.maximum(
        0,
        np.round(
            product_sales["Quantity_Sold"].values * demand_variation
        )
    ).astype(int)

    for strategy in strategies:

        env = simpy.Environment()
        results = []

        def inventory_process(env):

            stock = initial_stock
            pending_orders = []

            lead_time = base_lead_time

            reorder_point = average_demand * lead_time + safety_stock
            target_stock = reorder_point + average_demand * 7

            for day in range(30):

                deliveries = [
                    order for order in pending_orders
                    if order[0] <= day
                ]

                delivered_quantity = sum(order[1] for order in deliveries)
                stock += delivered_quantity

                pending_orders = [
                    order for order in pending_orders
                    if order[0] > day
                ]

                demand = run_demand[day]

                fulfilled = min(stock, demand)
                lost_sales = demand - fulfilled
                stock -= fulfilled

                inventory_position = stock + sum(
                    order[1] for order in pending_orders
                )

                order_quantity = 0

                if strategy == "Fixed Replenishment":

                    if inventory_position <= average_demand * lead_time:
                        if not pending_orders:
                            order_quantity = fixed_order_quantity

                elif strategy == "Reorder Point":

                    if inventory_position <= reorder_point:
                        if not pending_orders:
                            order_quantity = max(
                                0, round(target_stock - inventory_position)
                            )

                elif strategy == "Forecast-Based":

                    forecast_demand = average_demand

                    forecast_target = (
                        forecast_demand * lead_time
                        + safety_stock
                        + forecast_demand * 7
                    )

                    forecast_reorder_point = (
                        forecast_demand * lead_time + safety_stock
                    )

                    if inventory_position <= forecast_reorder_point:
                        if not pending_orders:
                            order_quantity = max(
                                0, round(forecast_target - inventory_position)
                            )

                if order_quantity > 0:
                    pending_orders.append(
                        (day + lead_time, order_quantity)
                    )

                results.append({
                    "Run": run + 1,
                    "Strategy": strategy,
                    "Day": day + 1,
                    "Demand": demand,
                    "Sales_Fulfilled": fulfilled,
                    "Lost_Sales": lost_sales,
                    "Inventory": stock,
                    "Deliveries": delivered_quantity,
                    "Order_Quantity": order_quantity
                })

                yield env.timeout(1)

        env.process(inventory_process(env))
        env.run()

        benchmark_results.extend(results)

benchmark_data = pd.DataFrame(benchmark_results)

benchmark_data.to_csv(
    "data/processed/benchmark_results.csv",
    index=False
)

summary = benchmark_data.groupby(
    ["Run", "Strategy"]
).agg(
    Total_Demand=("Demand", "sum"),
    Sales_Fulfilled=("Sales_Fulfilled", "sum"),
    Lost_Sales=("Lost_Sales", "sum"),
    Average_Inventory=("Inventory", "mean"),
    Total_Orders=("Order_Quantity", lambda x: (x > 0).sum())
)

summary["Service_Level"] = (
    summary["Sales_Fulfilled"] / summary["Total_Demand"] * 100
)

summary = summary.round(2)

summary.to_csv(
    "data/processed/benchmark_summary.csv"
)

final_summary = summary.groupby("Strategy").agg(
    Mean_Lost_Sales=("Lost_Sales", "mean"),
    Mean_Service_Level=("Service_Level", "mean"),
    Mean_Average_Inventory=("Average_Inventory", "mean"),
    Mean_Orders=("Total_Orders", "mean"),
    Std_Service_Level=("Service_Level", "std")
).round(2)

final_summary.to_csv(
    "data/processed/benchmark_final_comparison.csv"
)

print("Benchmarking Completed!")
print("Simulation Runs:", 30)
print("Strategies:", len(strategies))
print("Total Simulations:", 30 * len(strategies))

print("\nBenchmark Summary:\n")
print(final_summary.to_string())
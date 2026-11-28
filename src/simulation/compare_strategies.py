import pandas as pd
import simpy

sales = pd.read_csv("data/raw/sales.csv")
inventory_data = pd.read_csv("data/processed/inventory.csv")

sales["Date"] = pd.to_datetime(sales["Date"])

product_id = "P001"

product_sales = sales[sales["Product_ID"] == product_id].sort_values("Date").tail(30)

initial_stock = inventory_data.loc[
    inventory_data["Product_ID"] == product_id, "Current_Stock"
].iloc[0]

lead_time = inventory_data.loc[
    inventory_data["Product_ID"] == product_id, "Supplier_Lead_Time"
].iloc[0]

average_demand = product_sales["Quantity_Sold"].mean()

safety_stock = average_demand * 3
reorder_point = average_demand * lead_time + safety_stock
fixed_order_quantity = round(average_demand * 14)
target_stock = reorder_point + average_demand * 7

strategies = ["Fixed Replenishment", "Reorder Point", "Forecast-Based"]

all_results = []

for strategy in strategies:

    env = simpy.Environment()
    results = []

    def inventory_process(env):

        stock = initial_stock
        pending_orders = []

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

            demand = int(product_sales.iloc[day]["Quantity_Sold"])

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
                        order_quantity = max(0, target_stock - inventory_position)

            elif strategy == "Forecast-Based":

                forecast_demand = average_demand

                forecast_target = (
                    forecast_demand * lead_time
                    + safety_stock
                    + forecast_demand * 7
                )

                if inventory_position <= forecast_demand * lead_time + safety_stock:
                    if not pending_orders:
                        order_quantity = max(
                            0, round(forecast_target - inventory_position)
                        )

            if order_quantity > 0:
                pending_orders.append(
                    (day + lead_time, order_quantity)
                )

            results.append({
                "Strategy": strategy,
                "Day": day + 1,
                "Demand": demand,
                "Sales_Fulfilled": fulfilled,
                "Lost_Sales": lost_sales,
                "Inventory": stock,
                "Deliveries": delivered_quantity,
                "Order_Quantity": order_quantity,
                "Orders_Pending": len(pending_orders)
            })

            yield env.timeout(1)

    env.process(inventory_process(env))
    env.run()

    strategy_results = pd.DataFrame(results)
    all_results.extend(results)

comparison_data = pd.DataFrame(all_results)

comparison_data.to_csv(
    "data/processed/strategy_simulation_results.csv",
    index=False
)

summary = comparison_data.groupby("Strategy").agg(
    Total_Demand=("Demand", "sum"),
    Sales_Fulfilled=("Sales_Fulfilled", "sum"),
    Lost_Sales=("Lost_Sales", "sum"),
    Stockout_Days=("Lost_Sales", lambda x: (x > 0).sum()),
    Average_Inventory=("Inventory", "mean"),
    Total_Orders=("Order_Quantity", lambda x: (x > 0).sum())
)

summary["Service_Level"] = (
    summary["Sales_Fulfilled"] / summary["Total_Demand"] * 100
)

summary = summary.round(2)

summary.to_csv(
    "data/processed/strategy_comparison.csv"
)

print("Strategy Simulation Completed!\n")
print(summary.to_string())
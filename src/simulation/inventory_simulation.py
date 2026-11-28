import pandas as pd
import simpy

sales = pd.read_csv("data/raw/sales.csv")
inventory = pd.read_csv("data/processed/inventory.csv")

sales["Date"] = pd.to_datetime(sales["Date"])

product_id = "P001"

product_sales = sales[sales["Product_ID"] == product_id].sort_values("Date").tail(30)

initial_stock = inventory.loc[
    inventory["Product_ID"] == product_id, "Current_Stock"
].iloc[0]

lead_time = inventory.loc[
    inventory["Product_ID"] == product_id, "Supplier_Lead_Time"
].iloc[0]

average_demand = product_sales["Quantity_Sold"].mean()

reorder_point = average_demand * lead_time + average_demand * 3
order_quantity = round(average_demand * 14)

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

        sales_fulfilled = min(stock, demand)
        lost_sales = demand - sales_fulfilled

        stock -= sales_fulfilled

        if stock <= reorder_point and not pending_orders:
            delivery_day = day + lead_time
            pending_orders.append((delivery_day, order_quantity))

        results.append({
            "Day": day + 1,
            "Demand": demand,
            "Sales_Fulfilled": sales_fulfilled,
            "Lost_Sales": lost_sales,
            "Inventory": stock,
            "Deliveries": delivered_quantity,
            "Orders_Pending": len(pending_orders)
        })

        yield env.timeout(1)

env.process(inventory_process(env))
env.run()

simulation_results = pd.DataFrame(results)

simulation_results.to_csv(
    "data/processed/simulation_results.csv", index=False
)

total_demand = simulation_results["Demand"].sum()
total_fulfilled = simulation_results["Sales_Fulfilled"].sum()
total_lost = simulation_results["Lost_Sales"].sum()
stockout_days = (simulation_results["Lost_Sales"] > 0).sum()

service_level = (total_fulfilled / total_demand) * 100 if total_demand else 0

print("Inventory Simulation Completed!")
print("Product:", product_id)
print("Simulation Days:", len(simulation_results))
print("Initial Stock:", initial_stock)
print("Final Stock:", simulation_results.iloc[-1]["Inventory"])
print("Total Demand:", total_demand)
print("Sales Fulfilled:", total_fulfilled)
print("Lost Sales:", total_lost)
print("Stockout Days:", stockout_days)
print("Service Level:", round(service_level, 2), "%")

print("\nSimulation Sample:\n")
print(simulation_results.head(10).to_string(index=False))
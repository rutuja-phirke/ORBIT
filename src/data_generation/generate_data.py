import numpy as np
import pandas as pd

np.random.seed(42)

PRODUCT_COUNT = 200
CATEGORIES = ["Electronics", "Clothing", "Home", "Food", "Beauty"]

products = pd.DataFrame({
    "Product_ID": [f"P{i:03d}" for i in range(1, PRODUCT_COUNT + 1)],
    "Category": np.random.choice(CATEGORIES, PRODUCT_COUNT),
    "Unit_Price": np.round(np.random.uniform(100, 5000, PRODUCT_COUNT), 2),
    "Base_Demand": np.random.randint(5, 50, PRODUCT_COUNT)
})

print(products.head())
print("\nTotal Products:", len(products))

products.to_csv("data/raw/products.csv", index=False)
print("\nProducts dataset saved successfully!")

SUPPLIER_COUNT = 20

suppliers = pd.DataFrame({
    "Supplier_ID": [f"S{i:02d}" for i in range(1, SUPPLIER_COUNT + 1)],
    "Supplier_Name": [f"Supplier_{i}" for i in range(1, SUPPLIER_COUNT + 1)],
    "Lead_Time_Days": np.random.randint(2, 15, SUPPLIER_COUNT),
    "Reliability": np.round(np.random.uniform(0.85, 0.99, SUPPLIER_COUNT), 2),
    "Shipping_Cost": np.round(np.random.uniform(50, 500, SUPPLIER_COUNT), 2)
})

print("\n", suppliers.head())
print("\nTotal Suppliers:", len(suppliers))

suppliers.to_csv("data/raw/suppliers.csv", index=False)
print("Suppliers dataset saved successfully!")

WAREHOUSE_COUNT = 3

warehouses = pd.DataFrame({
    "Warehouse_ID": [f"W{i}" for i in range(1, WAREHOUSE_COUNT + 1)],
    "Warehouse_Name": [f"Warehouse_{i}" for i in range(1, WAREHOUSE_COUNT + 1)],
    "Location": ["Mumbai", "Pune", "Nashik"],
    "Capacity": np.random.randint(5000, 15000, WAREHOUSE_COUNT)
})

print("\n", warehouses)
print("\nTotal Warehouses:", len(warehouses))

warehouses.to_csv("data/raw/warehouses.csv", index=False)
print("Warehouses dataset saved successfully!")

DAYS = 250

dates = pd.date_range(start="2025-01-01", periods=DAYS)

sales_data = []

for date in dates:
    seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * date.dayofyear / 365)
    trend_factor = 1 + (date.dayofyear / 365) * 0.1
    promotion = np.random.choice([0, 1], p=[0.8, 0.2])

    for i in range(PRODUCT_COUNT):
        promo_factor = 1.3 if promotion else 1
        noise = np.random.uniform(0.8, 1.2)

        demand = products.loc[i, "Base_Demand"] * seasonal_factor * trend_factor * promo_factor * noise
        quantity = max(0, int(round(demand)))

        sales_data.append({
            "Date": date,
            "Product_ID": products.loc[i, "Product_ID"],
            "Quantity_Sold": quantity,
            "Unit_Price": products.loc[i, "Unit_Price"],
            "Promotion": promotion,
            "Revenue": round(quantity * products.loc[i, "Unit_Price"], 2)
        })

sales = pd.DataFrame(sales_data)

print("\n", sales.head())
print("\nTotal Sales Records:", len(sales))

sales.to_csv("data/raw/sales.csv", index=False)
print("Sales dataset saved successfully!")
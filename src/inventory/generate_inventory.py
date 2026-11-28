import pandas as pd
import numpy as np

products = pd.read_csv("data/raw/products.csv")

np.random.seed(42)

inventory = products[["Product_ID"]].copy()

inventory["Current_Stock"] = np.random.randint(20, 300, size=len(products))
inventory["Warehouse_ID"] = np.random.choice(["W001", "W002", "W003"], size=len(products))
inventory["Supplier_Lead_Time"] = np.random.randint(3, 15, size=len(products))

inventory.to_csv("data/processed/inventory.csv", index=False)

print("Initial inventory generated!")
print("\nTotal Products:", len(inventory))
print("\nTotal Stock:", inventory["Current_Stock"].sum())
print("\nWarehouses:", inventory["Warehouse_ID"].nunique())
print("\nSample:\n", inventory.head())
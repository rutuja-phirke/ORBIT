import pandas as pd

products = pd.read_csv("data/raw/products.csv")
sales = pd.read_csv("data/raw/sales.csv")
suppliers = pd.read_csv("data/raw/suppliers.csv")
warehouses = pd.read_csv("data/raw/warehouses.csv")

print("ORBIT DATA QUALITY REPORT")

print("\n--- Dataset Sizes ---")
print("Products:", len(products))
print("Sales:", len(sales))
print("Suppliers:", len(suppliers))
print("Warehouses:", len(warehouses))

print("\n--- Missing Values ---")
print("Products:", products.isnull().sum().sum())
print("Sales:", sales.isnull().sum().sum())
print("Suppliers:", suppliers.isnull().sum().sum())
print("Warehouses:", warehouses.isnull().sum().sum())

print("\n--- Duplicate Records ---")
print("Products:", products.duplicated().sum())
print("Sales:", sales.duplicated().sum())
print("Suppliers:", suppliers.duplicated().sum())
print("Warehouses:", warehouses.duplicated().sum())

print("\n--- Sales Validation ---")
print("Negative quantities:", (sales["Quantity_Sold"] < 0).sum())
print("Negative revenue:", (sales["Revenue"] < 0).sum())
print("Unique products in sales:", sales["Product_ID"].nunique())

print("\n--- Validation Complete ---")

print("\n--- Advanced Validation ---")

invalid_products = ~sales["Product_ID"].isin(products["Product_ID"])
print("Invalid product IDs:", invalid_products.sum())

sales["Date"] = pd.to_datetime(sales["Date"])

print("Unique dates:", sales["Date"].nunique())

records_per_product = sales.groupby("Product_ID").size()
print("Products with incorrect record count:", (records_per_product != 250).sum())

calculated_revenue = sales["Quantity_Sold"] * sales["Unit_Price"]
revenue_errors = (sales["Revenue"] - calculated_revenue).abs() > 0.01

print("Revenue calculation errors:", revenue_errors.sum())

print("\n--- Advanced Validation Complete ---")
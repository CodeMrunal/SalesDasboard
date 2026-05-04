import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

# Config
N = 5000
start_date = datetime(2022, 1, 1)
end_date = datetime(2024, 12, 31)

categories = {
    "Electronics":     {"products": ["Laptop", "Smartphone", "Tablet", "Headphones", "Smart Watch"], "price_range": (200, 1500)},
    "Clothing":        {"products": ["T-Shirt", "Jeans", "Jacket", "Shoes", "Dress"],               "price_range": (20, 200)},
    "Home & Kitchen":  {"products": ["Blender", "Cookware Set", "Coffee Maker", "Air Purifier", "Lamp"], "price_range": (30, 300)},
    "Books":           {"products": ["Fiction Novel", "Self-Help", "Textbook", "Biography", "Comics"], "price_range": (10, 80)},
    "Sports":          {"products": ["Yoga Mat", "Dumbbells", "Running Shoes", "Cycle Helmet", "Resistance Bands"], "price_range": (15, 250)},
}

regions = ["North", "South", "East", "West", "Central"]
cities = {
    "North":   ["Delhi", "Chandigarh", "Amritsar"],
    "South":   ["Chennai", "Bangalore", "Hyderabad"],
    "East":    ["Kolkata", "Bhubaneswar", "Patna"],
    "West":    ["Mumbai", "Pune", "Ahmedabad"],
    "Central": ["Nagpur", "Bhopal", "Indore"],
}
channels = ["Online", "Retail Store", "Wholesale"]
payment_methods = ["Credit Card", "UPI", "Net Banking", "Cash", "Debit Card"]

def random_date(start, end):
    return start + timedelta(days=random.randint(0, (end - start).days))

rows = []
for i in range(N):
    region = random.choice(regions)
    city = random.choice(cities[region])
    category = random.choice(list(categories.keys()))
    product = random.choice(categories[category]["products"])
    low, high = categories[category]["price_range"]
    unit_price = round(random.uniform(low, high), 2)
    quantity = random.randint(1, 10)
    discount_pct = random.choice([0, 0, 0, 5, 10, 15, 20])
    discount = round(unit_price * quantity * discount_pct / 100, 2)
    revenue = round(unit_price * quantity - discount, 2)
    cost = round(unit_price * quantity * random.uniform(0.4, 0.7), 2)
    profit = round(revenue - cost, 2)
    order_date = random_date(start_date, end_date)
    channel = random.choice(channels)
    payment = random.choice(payment_methods)
    customer_id = f"CUST{random.randint(1000, 3000):04d}"

    rows.append({
        "order_id":       f"ORD{i+1:05d}",
        "order_date":     order_date.strftime("%Y-%m-%d"),
        "customer_id":    customer_id,
        "region":         region,
        "city":           city,
        "category":       category,
        "product":        product,
        "channel":        channel,
        "payment_method": payment,
        "quantity":       quantity,
        "unit_price":     unit_price,
        "discount_pct":   discount_pct,
        "discount":       discount,
        "revenue":        revenue,
        "cost":           cost,
        "profit":         profit,
    })

df = pd.DataFrame(rows)
df.to_csv("sales_data.csv", index=False)
print(f"Generated {len(df)} rows")
print(df.head())
print(df.dtypes)

from faker import Faker
import pandas as pd
import random
import json
import os

fake = Faker()
random.seed(42)

print("Generating synthetic data...")

# Create directories
os.makedirs("bronze", exist_ok=True)
os.makedirs("data", exist_ok=True)

# Generate 5000 transactions
transactions = []
for i in range(5000):
    is_default = 1 if random.random() < 0.2 else 0
    trans = {
        "transaction_id": f"TXN_{i:06d}",
        "user_id": random.randint(1, 1000),
        "product_id": random.randint(1, 200),
        "transaction_date": fake.date_between(start_date="-1y", end_date="today").isoformat(),
        "amount": round(random.uniform(10, 500), 2),
        "installments": random.choice([2, 3, 4, 6]),
        "is_default": is_default,
        "payment_status": "default" if is_default else "completed",
        "device_type": random.choice(["mobile", "desktop", "tablet"]),
        "city": fake.city()
    }
    transactions.append(trans)

# Generate 1000 users
users = []
for i in range(1, 1001):
    user = {
        "user_id": i,
        "age": random.randint(18, 70),
        "annual_income": random.choice(["0-25k", "25k-50k", "50k-100k", "100k-150k"]),
        "account_age_days": random.randint(1, 730),
        "total_orders": random.randint(0, 30),
        "failed_payments": random.randint(0, 5),
        "successful_repayments": random.randint(0, 25),
        "city_tier": random.choice(["Tier1", "Tier2", "Tier3"])
    }
    total = user["failed_payments"] + user["successful_repayments"]
    user["repayment_ratio"] = round(user["successful_repayments"] / max(1, total), 2)
    users.append(user)

# Generate 200 products
products = []
categories = ["Electronics", "Fashion", "Home", "Beauty", "Sports"]
for i in range(1, 201):
    product = {
        "product_id": i,
        "name": f"Product_{i}",
        "category": random.choice(categories),
        "price": round(random.uniform(10, 500), 2),
        "rating": round(random.uniform(1, 5), 1),
        "is_bnpl_eligible": random.choice([True, True, True, False])
    }
    products.append(product)

# Save as JSON Lines format in bronze folder ONLY
with open('bronze/transactions.json', 'w') as f:
    for t in transactions:
        f.write(json.dumps(t) + '\n')

with open('bronze/users.json', 'w') as f:
    for u in users:
        f.write(json.dumps(u) + '\n')

with open('bronze/products.json', 'w') as f:
    for p in products:
        f.write(json.dumps(p) + '\n')

# Save as CSV in data folder ONLY (NO root CSV files)
pd.DataFrame(transactions).to_csv('data/transactions.csv', index=False)
pd.DataFrame(users).to_csv('data/users.csv', index=False)
pd.DataFrame(products).to_csv('data/products.csv', index=False)

print(f"Generated: {len(transactions)} transactions, {len(users)} users, {len(products)} products")
print("\nFiles saved:")
print("  📁 bronze/ (JSON format - for Azure Data Lake)")
print("    - bronze/transactions.json")
print("    - bronze/users.json")
print("    - bronze/products.json")
print("\n  📁 data/ (CSV format - for local backup)")
print("    - data/transactions.csv")
print("    - data/users.csv")
print("    - data/products.csv")
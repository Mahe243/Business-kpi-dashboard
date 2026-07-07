"""
generate_data.py
-----------------
Generates synthetic sample data for the Business KPI Dashboard:
  1. data/sales_data.csv      -> daily sales transactions (Revenue, Profit, Customers, Region, Category)
  2. data/feedback_data.csv   -> customer feedback text used for TextBlob sentiment analysis

Run this once before starting the dashboard (a sample dataset is already
included in the project, so this is optional unless you want fresh data).

Usage:
    python generate_data.py
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os
import random

SEED = 42
np.random.seed(SEED)
random.seed(SEED)

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ----------------------------------------------------------------------
# 1. SALES / REVENUE / PROFIT / CUSTOMER DATA
# ----------------------------------------------------------------------
REGIONS = ["North", "South", "East", "West"]
CATEGORIES = ["Electronics", "Apparel", "Home & Living", "Sports", "Beauty"]

START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2025, 12, 31)
date_range = pd.date_range(START_DATE, END_DATE, freq="D")

rows = []
customer_id_counter = 1000

for current_date in date_range:
    # number of transactions per day varies (weekday vs weekend, seasonal bump)
    month = current_date.month
    seasonal_factor = 1.3 if month in (11, 12) else (0.85 if month in (1, 2) else 1.0)
    weekend_factor = 1.2 if current_date.weekday() >= 5 else 1.0

    n_transactions = int(np.random.poisson(lam=6 * seasonal_factor * weekend_factor))

    for _ in range(n_transactions):
        region = random.choice(REGIONS)
        category = random.choice(CATEGORIES)

        base_price = {
            "Electronics": 250,
            "Apparel": 60,
            "Home & Living": 120,
            "Sports": 90,
            "Beauty": 45,
        }[category]

        units = np.random.randint(1, 6)
        revenue = round(base_price * units * np.random.uniform(0.85, 1.25) * seasonal_factor, 2)
        margin_pct = np.random.uniform(0.15, 0.40)  # profit margin varies by transaction
        profit = round(revenue * margin_pct, 2)

        # ~30% chance this transaction is from a brand-new customer
        is_new_customer = np.random.rand() < 0.30
        if is_new_customer:
            customer_id_counter += 1
        customer_id = f"CUST-{customer_id_counter}"

        rows.append({
            "Date": current_date.strftime("%Y-%m-%d"),
            "Region": region,
            "Category": category,
            "Units": units,
            "Revenue": revenue,
            "Profit": profit,
            "CustomerID": customer_id,
            "NewCustomer": is_new_customer,
        })

sales_df = pd.DataFrame(rows)
sales_df.to_csv(os.path.join(OUTPUT_DIR, "sales_data.csv"), index=False)
print(f"sales_data.csv created with {len(sales_df):,} rows -> {OUTPUT_DIR}/sales_data.csv")

# ----------------------------------------------------------------------
# 2. CUSTOMER FEEDBACK DATA (for TextBlob sentiment analysis)
# ----------------------------------------------------------------------
positive_templates = [
    "I absolutely love this product, it exceeded my expectations!",
    "Great quality and fast delivery, will buy again.",
    "Excellent customer service, very happy with my purchase.",
    "This is the best purchase I've made this year, highly recommend.",
    "Amazing value for money and works perfectly.",
    "Very satisfied with the product quality and packaging.",
    "Fantastic experience from start to finish, five stars.",
    "The support team was so helpful and quick to respond.",
]

neutral_templates = [
    "The product is okay, nothing special but does the job.",
    "Delivery took a bit longer than expected but the item is fine.",
    "It's an average product for the price.",
    "Works as described, no major issues so far.",
    "The packaging could be better but the product itself is fine.",
]

negative_templates = [
    "Very disappointed with the quality, it broke after one use.",
    "Terrible customer service, nobody responded to my emails.",
    "The product did not match the description at all.",
    "Delivery was extremely delayed and the item arrived damaged.",
    "I regret this purchase, would not recommend to anyone.",
    "Poor build quality for the price, not worth it.",
]

feedback_rows = []
feedback_id = 1
for current_date in pd.date_range(START_DATE, END_DATE, freq="3D"):
    n_feedback = np.random.randint(1, 4)
    for _ in range(n_feedback):
        bucket = np.random.choice(["pos", "neu", "neg"], p=[0.55, 0.25, 0.20])
        text = {
            "pos": random.choice(positive_templates),
            "neu": random.choice(neutral_templates),
            "neg": random.choice(negative_templates),
        }[bucket]

        feedback_rows.append({
            "FeedbackID": feedback_id,
            "Date": current_date.strftime("%Y-%m-%d"),
            "Region": random.choice(REGIONS),
            "Category": random.choice(CATEGORIES),
            "FeedbackText": text,
        })
        feedback_id += 1

feedback_df = pd.DataFrame(feedback_rows)
feedback_df.to_csv(os.path.join(OUTPUT_DIR, "feedback_data.csv"), index=False)
print(f"feedback_data.csv created with {len(feedback_df):,} rows -> {OUTPUT_DIR}/feedback_data.csv")

print("\nData generation complete. You can now run: streamlit run app.py")

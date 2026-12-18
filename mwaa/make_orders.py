"""Make today's orders file: python make_orders.py

Writes orders_<date>.csv with orders from all six outlets,
plus three bad rows for the DAG to clean out.
"""

import csv
import random
from datetime import datetime, timezone

day = datetime.now(timezone.utc).date().isoformat()  # UTC, same as the DAG's {{ ds }}
outlets = ["Gotri", "Alkapuri", "Fatehgunj", "Sayajigunj", "Akota", "Manjalpur"]
menu = {"Cutting Chai": 15, "Masala Chai": 25, "Adrak Chai": 25, "Bun Maska": 40}

rows = []
for n in range(1, 1001):
    item = random.choice(list(menu))
    qty = random.randint(1, 4)
    rows.append([random.choice(outlets), n, item, qty, qty * menu[item]])

rows.append(rows[0])                          # an order entered twice
rows.append(["Akota", 1001, "Masala Chai", -2, -50])  # a negative quantity
rows.append(["Gotri", 1002, None, 1, 15])     # a missing item

with open(f"orders_{day}.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["outlet", "order_id", "item", "qty", "amount"])
    writer.writerows(rows)
print(f"orders_{day}.csv: {len(rows)} rows")

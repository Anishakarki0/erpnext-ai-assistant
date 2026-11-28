import csv
import os
import subprocess
import sys

filename = os.environ.get("SALES_CSV_FILE", "sales_orders.csv")

result = subprocess.run(
    [sys.executable, "csv_validator.py", filename],
    capture_output=True,
    text=True
)

if result.returncode != 0:
    print("Cannot load Sales Orders:")
    print(result.stdout.strip() or result.stderr.strip())
    raise SystemExit(1)

aliases = {
    "Sales Order ID": "name",
    "Customer Name": "customer",
    "Grand Total": "grand_total",
    "Status": "status"
}

with open(filename, newline="", encoding="utf-8-sig") as file:
    sales_orders = [
        {aliases.get(k, k): v for k, v in row.items()}
        for row in csv.DictReader(file)
    ]

for order in sales_orders:
    order["grand_total"] = float(order["grand_total"])

from collections import defaultdict

from sales_data import sales_orders

customer_totals = defaultdict(float)

for order in sales_orders:
    customer_totals[order["customer"]] += order["grand_total"]

print("ERPNext AI Business Assistant")
print("=" * 45)
print("CUSTOMER SALES ANALYSIS")
print()

for customer, total in sorted(
    customer_totals.items(),
    key=lambda item: item[1],
    reverse=True
):
    print(f"{customer}: {total:,.2f}")

if not customer_totals:
    print("No Sales Orders found in the selected CSV.")
    print("No customer data available for analysis.")
    raise SystemExit(0)

top_customer = max(customer_totals, key=customer_totals.get)

print()
print("TOP CUSTOMER")
print(f"{top_customer}: {customer_totals[top_customer]:,.2f}")

print()
print("RECOMMENDATION")
print(f"Maintain strong relationships with {top_customer}.")

from sales_data import sales_orders

total_orders = len(sales_orders)
pending_orders = [o for o in sales_orders if o["status"] == "To Deliver"]
completed_orders = [o for o in sales_orders if o["status"] == "Completed"]

pending_percentage = (len(pending_orders) / total_orders * 100) if total_orders else 0

print("ERPNext AI Business Assistant")
print("=" * 45)
print("BUSINESS HEALTH REPORT")
print()
print(f"Total Orders: {total_orders}")
print(f"Completed Orders: {len(completed_orders)}")
print(f"Pending Deliveries: {len(pending_orders)}")
print(f"Pending Delivery Rate: {pending_percentage:.1f}%")
print()

if total_orders == 0:
    print("Delivery Attention Level: NO DATA")
    print("Recommendation: Import Sales Orders to generate a business health report.")
    raise SystemExit(0)

if pending_percentage >= 50:
    print("Delivery Attention Level: HIGH")
    print("Recommendation: Prioritize pending deliveries.")
elif pending_percentage >= 25:
    print("Delivery Attention Level: MODERATE")
    print("Recommendation: Monitor outstanding deliveries.")
else:
    print("Delivery Attention Level: LOW")
    print("Recommendation: Continue monitoring delivery performance.")

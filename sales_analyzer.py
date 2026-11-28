from sales_data import sales_orders

def analyze_sales_orders(orders):
    total_value = sum(order["grand_total"] for order in orders)

    pending_orders = [
        order for order in orders
        if order["status"] == "To Deliver"
    ]

    completed_orders = [
        order for order in orders
        if order["status"] == "Completed"
    ]

    pending_value = sum(order["grand_total"] for order in pending_orders)
    completed_value = sum(order["grand_total"] for order in completed_orders)

    print("ERPNext AI Business Assistant")
    print("=" * 45)
    print("SMART SALES ANALYSIS")
    print()

    print(f"Total Sales Orders: {len(orders)}")
    print(f"Total Order Value: {total_value:,.2f}")
    print(f"Pending Delivery Orders: {len(pending_orders)}")
    print(f"Pending Delivery Value: {pending_value:,.2f}")
    print(f"Completed Order Value: {completed_value:,.2f}")

    if orders:
        highest_order = max(orders, key=lambda order: order["grand_total"])
        print()
        print("Highest Value Order:")
        print(f"{highest_order['name']} - {highest_order['customer']}")
        print(f"Value: {highest_order['grand_total']:,.2f}")

    print()
    print("BUSINESS RECOMMENDATIONS")

    if pending_orders:
        print(f"- Follow up on {len(pending_orders)} pending deliveries.")
        print(f"- Prioritize delivery of orders worth {pending_value:,.2f}.")
    else:
        print("- No pending deliveries require attention.")

    print("- Review customer purchasing patterns.")

analyze_sales_orders(sales_orders)

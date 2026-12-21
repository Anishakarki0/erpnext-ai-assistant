from analytics_engine import generate_business_metrics


def analyze_sales_orders(orders):
    metrics = generate_business_metrics(orders)
    sales = metrics["sales"]
    scope = metrics["dataset_scope"]

    print("ERPNext AI Business Assistant")
    print("=" * 45)
    print("SMART SALES ANALYSIS")
    print()

    if scope["scope_verified"]:
        print(f"Company: {scope['company']}")
        print(f"Currency: {scope['currency']}")
    else:
        print("Company and currency: Unverified")

    print()
    print(f"Total Sales Orders: {sales['total_orders']}")
    print(f"Total Order Value: {sales['total_order_value']:,.2f}")
    print(f"Completed Orders: {sales['completed_orders']}")
    print(f"Completed Order Value: {sales['completed_value']:,.2f}")
    print(f"Pending Delivery Orders: {sales['pending_orders']}")
    print(f"Pending Delivery Order Value: {sales['pending_value']:,.2f}")
    print(f"Pending Billing Orders: {sales['pending_billing_orders']}")
    print(f"Pending Billing Order Value: {sales['pending_billing_value']:,.2f}")
    print(f"On Hold Orders: {sales['on_hold_orders']}")
    print(f"Closed Orders: {sales['closed_orders']}")
    print(f"Excluded Orders: {sales['excluded_orders']}")
    print(f"Unknown Status Orders: {sales['unknown_status_orders']}")

    highest = sales["highest_value_order"]

    if highest:
        print()
        print("HIGHEST VALUE ORDER")
        print(f"{highest['name']} - {highest['customer']}")
        print(f"Order Value: {highest['grand_total']:,.2f}")

    print()
    print("BUSINESS RECOMMENDATIONS")

    if not sales["total_orders"]:
        print("- No eligible Sales Orders available.")
        return

    if sales["unknown_status_orders"]:
        print("- Review unrecognized order statuses.")

    if sales["pending_orders"]:
        print("- Follow up on known pending deliveries.")
    elif not sales["unknown_status_orders"]:
        print("- No active pending deliveries identified.")

    if sales["pending_billing_orders"]:
        print("- Review orders requiring billing.")

    if sales["on_hold_orders"]:
        print("- Review orders currently on hold.")

    print("- Review customer purchasing patterns.")
    print()
    print("Note: Order values are not revenue or outstanding balances.")


if __name__ == "__main__":
    from sales_data import sales_orders

    analyze_sales_orders(sales_orders)

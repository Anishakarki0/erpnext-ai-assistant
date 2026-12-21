from analytics_engine import generate_business_metrics


def analyze_business_health(orders):
    metrics = generate_business_metrics(orders)

    sales = metrics["sales"]
    health = metrics["business_health"]
    scope = metrics["dataset_scope"]

    print("ERPNext AI Business Assistant")
    print("=" * 45)
    print("BUSINESS HEALTH REPORT")
    print()

    if scope["scope_verified"]:
        print(f"Company: {scope['company']}")
        print(f"Currency: {scope['currency']}")
    else:
        print("Company and currency: Unverified")

    print()
    print(f"Total Orders: {sales['total_orders']}")
    print(f"Completed Orders: {sales['completed_orders']}")
    print(f"Open Orders: {sales['open_orders']}")
    print(f"Pending Deliveries: {sales['pending_orders']}")
    print(f"Pending Billing: {sales['pending_billing_orders']}")
    print(f"On Hold Orders: {sales['on_hold_orders']}")
    print(f"Closed Orders: {sales['closed_orders']}")
    print(f"Excluded Orders: {sales['excluded_orders']}")
    print(f"Unknown Status Orders: {sales['unknown_status_orders']}")

    rate = health["pending_delivery_rate"]
    level = health["delivery_attention_level"]

    print()
    print(f"Pending Delivery Rate: {rate:.2f}%")
    print(f"Delivery Attention Level: {level}")

    recommendations = {
        "NO DATA": "Import eligible Sales Orders for analysis.",
        "UNKNOWN": "Review unrecognized statuses before assessing delivery risk.",
        "HIGH": "Prioritize known pending deliveries.",
        "MODERATE": "Monitor outstanding deliveries.",
        "LOW": "Continue monitoring delivery performance.",
    }

    print()
    print("BUSINESS RECOMMENDATIONS")
    print(f"- {recommendations[level]}")

    if sales["pending_billing_orders"]:
        print("- Review orders requiring billing.")

    if sales["on_hold_orders"]:
        print("- Investigate orders currently on hold.")

    print()
    print("Note: Delivery attention is a status-based indicator,")
    print("not a complete assessment of financial business health.")


if __name__ == "__main__":
    from sales_data import sales_orders

    analyze_business_health(sales_orders)

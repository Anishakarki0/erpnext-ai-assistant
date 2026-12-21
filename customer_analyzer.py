from analytics_engine import generate_business_metrics


def analyze_customers(orders):
    metrics = generate_business_metrics(orders)

    customers = metrics["customers"]
    sales = metrics["sales"]
    scope = metrics["dataset_scope"]

    print("ERPNext AI Business Assistant")
    print("=" * 45)
    print("CUSTOMER SALES ANALYSIS")
    print()

    if scope["scope_verified"]:
        print(f"Company: {scope['company']}")
        print(f"Currency: {scope['currency']}")
    else:
        print("Company and currency: Unverified")

    print()
    print(f"Total Customers: {customers['total_customers']}")
    print(f"Eligible Sales Orders: {sales['total_orders']}")
    print(f"Excluded Orders: {sales['excluded_orders']}")
    print()

    rankings = customers["rankings"]

    if not rankings:
        print("No eligible customer data available.")
        return

    print("CUSTOMER RANKINGS")
    print("-" * 45)

    for rank, customer in enumerate(rankings, start=1):
        name = customer["customer"]
        value = customer["total_value"]

        print(f"{rank}. {name}: {value:,.2f}")

    top = rankings[0]

    print()
    print("TOP CUSTOMER")
    print(f"Customer: {top['customer']}")
    print(f"Total Order Value: {top['total_value']:,.2f}")

    print()
    print("BUSINESS RECOMMENDATIONS")
    print("- Review customer purchasing patterns.")
    print("- Maintain relationships with high-value customers.")

    if sales["unknown_status_orders"]:
        print("- Review unrecognized order statuses.")

    print()
    print("Note: Customer rankings are based on order value,")
    print("not recognized revenue or actual profitability.")


if __name__ == "__main__":
    from sales_data import sales_orders

    analyze_customers(sales_orders)

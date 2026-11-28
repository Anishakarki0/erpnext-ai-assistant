from collections import defaultdict


def generate_business_metrics(orders):
    total_orders = len(orders)
    total_value = sum(order["grand_total"] for order in orders)

    pending = [
        order for order in orders
        if order["status"] == "To Deliver"
    ]

    completed = [
        order for order in orders
        if order["status"] == "Completed"
    ]

    customer_totals = defaultdict(float)

    for order in orders:
        customer_totals[order["customer"]] += order["grand_total"]

    ranked_customers = sorted(
        customer_totals.items(),
        key=lambda item: item[1],
        reverse=True
    )

    pending_rate = (
        len(pending) / total_orders * 100
        if total_orders else 0
    )

    if not total_orders:
        attention_level = "NO DATA"
    elif pending_rate >= 50:
        attention_level = "HIGH"
    elif pending_rate >= 25:
        attention_level = "MODERATE"
    else:
        attention_level = "LOW"

    return {
        "sales": {
            "total_orders": total_orders,
            "total_order_value": total_value,
            "pending_orders": len(pending),
            "pending_value": sum(
                order["grand_total"] for order in pending
            ),
            "completed_orders": len(completed),
            "completed_value": sum(
                order["grand_total"] for order in completed
            )
        },
        "customers": {
            "total_customers": len(customer_totals),
            "top_customer": (
                ranked_customers[0][0]
                if ranked_customers else None
            ),
            "rankings": [
                {"customer": customer, "total_value": value}
                for customer, value in ranked_customers
            ]
        },
        "business_health": {
            "pending_delivery_rate": round(pending_rate, 2),
            "delivery_attention_level": attention_level
        }
    }

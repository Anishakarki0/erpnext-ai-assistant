from collections import defaultdict
from decimal import Decimal, localcontext

from financial_values import parse_order_amount
from order_status import classify_order_status
from dataset_scope import validate_dataset_scope


class AnalyticsValidationError(ValueError):
    pass


def validate_orders(orders):
    if not isinstance(orders, (list, tuple)):
        raise AnalyticsValidationError(
            "Sales Orders must be a list or tuple."
        )

    validated = []
    seen_names = set()

    for order in orders:
        if not isinstance(order, dict):
            raise AnalyticsValidationError(
                "Invalid Sales Order record."
            )

        record = dict(order)

        for field in ("name", "customer", "status"):
            value = record.get(field)

            if not isinstance(value, str) or not value.strip():
                raise AnalyticsValidationError(
                    f"Invalid Sales Order field: {field}."
                )

            record[field] = value.strip()

        name = record["name"]

        if name in seen_names:
            raise AnalyticsValidationError(
                "Duplicate Sales Order detected."
            )

        seen_names.add(name)

        record["grand_total"] = parse_order_amount(
            record.get("grand_total")
        )

        validated.append(record)

    return validated


def numeric_amount(amount):
    if amount == amount.to_integral_value():
        return int(amount)

    result = float(amount)

    if Decimal(str(result)) != amount:
        raise AnalyticsValidationError(
            "Monetary total cannot be represented safely "
            "using the current numeric output format."
        )

    return result


def generate_business_metrics(orders):
    orders = validate_orders(orders)
    scope = validate_dataset_scope(orders)

    with localcontext() as context:
        context.prec = 40
        metrics = calculate_metrics(orders)
        metrics["dataset_scope"] = scope
        return metrics


def calculate_metrics(orders):
    source_order_count = len(orders)
    status_breakdown = defaultdict(int)
    category_breakdown = defaultdict(int)
    included_orders = []

    for order in orders:
        classification = classify_order_status(order["status"])
        status_breakdown[order["status"]] += 1
        category_breakdown[classification.category] += 1

        if not classification.excluded:
            included_orders.append(order)

    orders = included_orders
    total_orders = len(orders)

    total_value = sum(
        (order["grand_total"] for order in orders),
        Decimal("0"),
    )

    pending = [
        order for order in orders
        if classify_order_status(order["status"]).delivery_pending
    ]

    billing_pending = [
        order for order in orders
        if classify_order_status(order["status"]).billing_pending
    ]

    completed = [
        order for order in orders
        if order["status"] == "Completed"
    ]

    highest_order = min(
        orders,
        key=lambda order: (
            -order["grand_total"],
            order["name"],
        ),
        default=None,
    )

    customer_totals = defaultdict(Decimal)

    for order in orders:
        customer_totals[order["customer"]] += order["grand_total"]

    ranked_customers = sorted(
        customer_totals.items(),
        key=lambda item: (-item[1], item[0]),
    )

    pending_rate = (
        len(pending) / total_orders * 100
        if total_orders else 0
    )

    if not total_orders:
        attention_level = "NO DATA"
    elif category_breakdown["unknown"]:
        attention_level = "UNKNOWN"
    elif pending_rate >= 50:
        attention_level = "HIGH"
    elif pending_rate >= 25:
        attention_level = "MODERATE"
    else:
        attention_level = "LOW"

    return {
        "sales": {
            "total_orders": total_orders,
            "source_order_count": source_order_count,
            "excluded_orders": source_order_count - total_orders,
            "draft_orders": category_breakdown["draft"],
            "cancelled_orders": category_breakdown["cancelled"],
            "open_orders": category_breakdown["open"],
            "on_hold_orders": category_breakdown["on_hold"],
            "closed_orders": category_breakdown["closed"],
            "unknown_status_orders": category_breakdown["unknown"],
            "pending_billing_orders": len(billing_pending),
            "pending_billing_value": numeric_amount(sum(
                (order["grand_total"] for order in billing_pending),
                Decimal("0"),
            )),
            "status_breakdown": dict(sorted(status_breakdown.items())),
            "total_order_value": numeric_amount(total_value),
            "highest_value_order": (
                {
                    "name": highest_order["name"],
                    "customer": highest_order["customer"],
                    "grand_total": numeric_amount(
                        highest_order["grand_total"]
                    ),
                }
                if highest_order else None
            ),
            "pending_orders": len(pending),
            "pending_value": numeric_amount(sum(
                (order["grand_total"] for order in pending),
                Decimal("0"),
            )),
            "completed_orders": len(completed),
            "completed_value": numeric_amount(sum(
                (order["grand_total"] for order in completed),
                Decimal("0"),
            )),
        },
        "customers": {
            "total_customers": len(customer_totals),
            "top_customer": (
                ranked_customers[0][0]
                if ranked_customers else None
            ),
            "rankings": [
                {
                    "customer": customer,
                    "total_value": numeric_amount(value),
                }
                for customer, value in ranked_customers
            ],
        },
        "business_health": {
            "pending_delivery_rate": round(pending_rate, 2),
            "delivery_attention_level": attention_level,
        },
    }

from dataclasses import dataclass


@dataclass(frozen=True)
class OrderStatus:
    category: str
    delivery_pending: bool = False
    billing_pending: bool = False
    excluded: bool = False


STATUS_RULES = {
    "To Deliver and Bill": OrderStatus(
        "open",
        delivery_pending=True,
        billing_pending=True,
    ),
    "To Deliver": OrderStatus(
        "open",
        delivery_pending=True,
    ),
    "To Bill": OrderStatus(
        "open",
        billing_pending=True,
    ),
    "Completed": OrderStatus("completed"),
    "On Hold": OrderStatus("on_hold"),
    "Closed": OrderStatus("closed"),
    "Draft": OrderStatus("draft", excluded=True),
    "Cancelled": OrderStatus("cancelled", excluded=True),
    "Canceled": OrderStatus("cancelled", excluded=True),
}


def classify_order_status(status):
    if not isinstance(status, str) or not status.strip():
        raise ValueError("Invalid Sales Order status.")

    return STATUS_RULES.get(
        status.strip(),
        OrderStatus("unknown"),
    )

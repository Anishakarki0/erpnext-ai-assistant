import unittest

from order_status import classify_order_status
from analytics_engine import generate_business_metrics


def make_order(number, status, amount=100):
    return {
        "name": f"SO-{number:03d}",
        "customer": "Demo Customer",
        "grand_total": amount,
        "status": status,
    }


class TestOrderStatus(unittest.TestCase):

    def test_delivery_and_billing(self):
        result = classify_order_status("To Deliver and Bill")
        self.assertTrue(result.delivery_pending)
        self.assertTrue(result.billing_pending)
        self.assertEqual(result.category, "open")

    def test_delivery_only(self):
        result = classify_order_status("To Deliver")
        self.assertTrue(result.delivery_pending)
        self.assertFalse(result.billing_pending)

    def test_billing_only(self):
        result = classify_order_status("To Bill")
        self.assertFalse(result.delivery_pending)
        self.assertTrue(result.billing_pending)

    def test_completed(self):
        result = classify_order_status("Completed")
        self.assertEqual(result.category, "completed")
        self.assertFalse(result.delivery_pending)
        self.assertFalse(result.billing_pending)

    def test_on_hold(self):
        result = classify_order_status("On Hold")
        self.assertEqual(result.category, "on_hold")
        self.assertFalse(result.delivery_pending)
        self.assertFalse(result.billing_pending)

    def test_closed(self):
        result = classify_order_status("Closed")
        self.assertEqual(result.category, "closed")
        self.assertFalse(result.delivery_pending)
        self.assertFalse(result.billing_pending)

    def test_excluded_statuses(self):
        for status in ["Draft", "Cancelled", "Canceled"]:
            with self.subTest(status=status):
                self.assertTrue(
                    classify_order_status(status).excluded
                )

    def test_unknown_status(self):
        result = classify_order_status("Custom Status")
        self.assertEqual(result.category, "unknown")
        self.assertFalse(result.delivery_pending)
        self.assertFalse(result.billing_pending)

    def test_invalid_status(self):
        for value in [None, "", "   ", 123, True]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    classify_order_status(value)

    def test_status_normalization(self):
        self.assertEqual(
            classify_order_status(" Completed "),
            classify_order_status("Completed"),
        )

    def test_combined_operational_metrics(self):
        orders = [
            make_order(1, "To Deliver and Bill", 100),
            make_order(2, "To Deliver", 200),
            make_order(3, "To Bill", 300),
            make_order(4, "Completed", 400),
            make_order(5, "On Hold", 500),
            make_order(6, "Closed", 600),
            make_order(7, "Draft", 700),
            make_order(8, "Cancelled", 800),
        ]

        result = generate_business_metrics(orders)
        sales = result["sales"]

        self.assertEqual(sales["source_order_count"], 8)
        self.assertEqual(sales["total_orders"], 6)
        self.assertEqual(sales["excluded_orders"], 2)
        self.assertEqual(sales["total_order_value"], 2100)
        self.assertEqual(sales["pending_orders"], 2)
        self.assertEqual(sales["pending_value"], 300)
        self.assertEqual(sales["pending_billing_orders"], 2)
        self.assertEqual(sales["pending_billing_value"], 400)
        self.assertEqual(sales["completed_orders"], 1)
        self.assertEqual(sales["completed_value"], 400)
        self.assertEqual(sales["open_orders"], 3)
        self.assertEqual(sales["on_hold_orders"], 1)
        self.assertEqual(sales["closed_orders"], 1)
        self.assertEqual(sales["draft_orders"], 1)
        self.assertEqual(sales["cancelled_orders"], 1)

    def test_excluded_orders_do_not_affect_customers(self):
        orders = [
            make_order(1, "Completed", 100),
            {
                **make_order(2, "Cancelled", 9999),
                "customer": "Excluded Customer",
            },
        ]

        result = generate_business_metrics(orders)

        self.assertEqual(
            result["customers"]["total_customers"], 1
        )
        self.assertEqual(
            result["sales"]["total_order_value"], 100
        )

    def test_all_orders_excluded(self):
        result = generate_business_metrics([
            make_order(1, "Draft"),
            make_order(2, "Cancelled"),
        ])

        self.assertEqual(result["sales"]["total_orders"], 0)
        self.assertEqual(result["sales"]["total_order_value"], 0)
        self.assertEqual(result["sales"]["excluded_orders"], 2)
        self.assertEqual(
            result["business_health"]["delivery_attention_level"],
            "NO DATA",
        )

    def test_unknown_status_attention(self):
        result = generate_business_metrics([
            make_order(1, "Custom Status"),
            make_order(2, "Completed"),
        ])

        self.assertEqual(
            result["sales"]["unknown_status_orders"], 1
        )
        self.assertEqual(
            result["business_health"]["delivery_attention_level"],
            "UNKNOWN",
        )

    def test_status_breakdown(self):
        result = generate_business_metrics([
            make_order(1, "Completed"),
            make_order(2, "Completed"),
            make_order(3, "Draft"),
        ])

        self.assertEqual(
            result["sales"]["status_breakdown"],
            {"Completed": 2, "Draft": 1},
        )

    def test_delivery_rate_excludes_cancelled_orders(self):
        result = generate_business_metrics([
            make_order(1, "To Deliver and Bill"),
            make_order(2, "Completed"),
            make_order(3, "Cancelled"),
            make_order(4, "Draft"),
        ])

        self.assertEqual(
            result["business_health"]["pending_delivery_rate"],
            50.0,
        )
        self.assertEqual(
            result["business_health"]["delivery_attention_level"],
            "HIGH",
        )


if __name__ == "__main__":
    unittest.main()

import unittest

from analytics_engine import generate_business_metrics


class TestAnalyticsEngine(unittest.TestCase):

    def setUp(self):
        self.orders = [
            {
                "name": "DEMO-0001",
                "customer": "Demo Customer A",
                "grand_total": 12000,
                "status": "Completed",
            },
            {
                "name": "DEMO-0002",
                "customer": "Demo Customer B",
                "grand_total": 25000,
                "status": "To Deliver",
            },
            {
                "name": "DEMO-0003",
                "customer": "Demo Customer A",
                "grand_total": 15000,
                "status": "Completed",
            },
            {
                "name": "DEMO-0004",
                "customer": "Demo Customer C",
                "grand_total": 10000,
                "status": "To Deliver",
            },
        ]

    def test_total_orders(self):
        metrics = generate_business_metrics(self.orders)
        self.assertEqual(metrics["sales"]["total_orders"], 4)

    def test_total_order_value(self):
        metrics = generate_business_metrics(self.orders)
        self.assertEqual(
            metrics["sales"]["total_order_value"], 62000
        )

    def test_pending_orders(self):
        metrics = generate_business_metrics(self.orders)
        self.assertEqual(metrics["sales"]["pending_orders"], 2)
        self.assertEqual(metrics["sales"]["pending_value"], 35000)

    def test_completed_orders(self):
        metrics = generate_business_metrics(self.orders)
        self.assertEqual(metrics["sales"]["completed_orders"], 2)
        self.assertEqual(metrics["sales"]["completed_value"], 27000)

    def test_total_customers(self):
        metrics = generate_business_metrics(self.orders)
        self.assertEqual(
            metrics["customers"]["total_customers"], 3
        )

    def test_top_customer(self):
        metrics = generate_business_metrics(self.orders)
        self.assertEqual(
            metrics["customers"]["top_customer"],
            "Demo Customer A",
        )

    def test_customer_rankings(self):
        metrics = generate_business_metrics(self.orders)
        self.assertEqual(
            metrics["customers"]["rankings"],
            [
                {"customer": "Demo Customer A", "total_value": 27000},
                {"customer": "Demo Customer B", "total_value": 25000},
                {"customer": "Demo Customer C", "total_value": 10000},
            ],
        )

    def test_pending_delivery_rate(self):
        metrics = generate_business_metrics(self.orders)
        self.assertEqual(
            metrics["business_health"]["pending_delivery_rate"],
            50,
        )

    def test_high_delivery_attention(self):
        metrics = generate_business_metrics(self.orders)
        self.assertEqual(
            metrics["business_health"]["delivery_attention_level"],
            "HIGH",
        )

    def test_moderate_delivery_attention(self):
        orders = [dict(order) for order in self.orders]
        orders[3]["status"] = "Completed"

        metrics = generate_business_metrics(orders)

        self.assertEqual(
            metrics["business_health"]["pending_delivery_rate"],
            25,
        )
        self.assertEqual(
            metrics["business_health"]["delivery_attention_level"],
            "MODERATE",
        )

    def test_low_delivery_attention(self):
        orders = [
            dict(order, status="Completed")
            for order in self.orders
        ]

        metrics = generate_business_metrics(orders)

        self.assertEqual(
            metrics["business_health"]["pending_delivery_rate"],
            0,
        )
        self.assertEqual(
            metrics["business_health"]["delivery_attention_level"],
            "LOW",
        )

    def test_empty_dataset(self):
        metrics = generate_business_metrics([])

        self.assertEqual(metrics["sales"]["total_orders"], 0)
        self.assertEqual(metrics["sales"]["total_order_value"], 0)
        self.assertEqual(metrics["sales"]["pending_orders"], 0)
        self.assertEqual(metrics["sales"]["completed_orders"], 0)
        self.assertEqual(metrics["customers"]["total_customers"], 0)
        self.assertIsNone(metrics["customers"]["top_customer"])
        self.assertEqual(metrics["customers"]["rankings"], [])
        self.assertEqual(
            metrics["business_health"]["pending_delivery_rate"], 0
        )
        self.assertEqual(
            metrics["business_health"]["delivery_attention_level"],
            "NO DATA",
        )


if __name__ == "__main__":
    unittest.main()

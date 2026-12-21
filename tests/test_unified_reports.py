import unittest
from io import StringIO
from contextlib import redirect_stdout

from analytics_engine import generate_business_metrics
from sales_analyzer import analyze_sales_orders
from customer_analyzer import analyze_customers
from business_health import analyze_business_health
from dataset_scope import DatasetScopeError


def make_order(number, amount, status, customer="Customer A"):
    return {
        "name": f"SO-{number:03d}",
        "customer": customer,
        "grand_total": amount,
        "status": status,
        "company": "Demo Company",
        "currency": "NPR",
    }


def capture_report(report, orders):
    output = StringIO()

    with redirect_stdout(output):
        report(orders)

    return output.getvalue()


class TestUnifiedReports(unittest.TestCase):

    def setUp(self):
        self.orders = [
            make_order(1, 1000, "Completed"),
            make_order(2, 2000, "To Deliver and Bill", "Customer B"),
            make_order(3, 500, "To Bill"),
            make_order(4, 9000, "Cancelled", "Excluded Customer"),
            make_order(5, 8000, "Draft", "Draft Customer"),
        ]

    def test_sales_totals(self):
        output = capture_report(
            analyze_sales_orders, self.orders
        )

        self.assertIn("Total Sales Orders: 3", output)
        self.assertIn("Total Order Value: 3,500.00", output)
        self.assertIn("Excluded Orders: 2", output)

    def test_delivery_and_billing(self):
        output = capture_report(
            analyze_sales_orders, self.orders
        )

        self.assertIn("Pending Delivery Orders: 1", output)
        self.assertIn("Pending Billing Orders: 2", output)
        self.assertIn(
            "Pending Billing Order Value: 2,500.00",
            output
        )

    def test_highest_value_order(self):
        metrics = generate_business_metrics(self.orders)

        self.assertEqual(
            metrics["sales"]["highest_value_order"],
            {
                "name": "SO-002",
                "customer": "Customer B",
                "grand_total": 2000,
            }
        )

    def test_highest_order_output(self):
        output = capture_report(
            analyze_sales_orders, self.orders
        )

        self.assertIn("SO-002 - Customer B", output)
        self.assertNotIn("Excluded Customer", output)

    def test_highest_order_tie(self):
        orders = [
            make_order(2, 1000, "Completed"),
            make_order(1, 1000, "Completed"),
        ]

        result = generate_business_metrics(orders)

        self.assertEqual(
            result["sales"]["highest_value_order"]["name"],
            "SO-001"
        )

    def test_customer_rankings(self):
        output = capture_report(
            analyze_customers, self.orders
        )

        self.assertIn("Total Customers: 2", output)
        self.assertIn("1. Customer B: 2,000.00", output)
        self.assertIn("2. Customer A: 1,500.00", output)

    def test_excluded_customers(self):
        output = capture_report(
            analyze_customers, self.orders
        )

        self.assertNotIn("Excluded Customer", output)
        self.assertNotIn("Draft Customer", output)

    def test_business_health(self):
        output = capture_report(
            analyze_business_health, self.orders
        )

        self.assertIn("Total Orders: 3", output)
        self.assertIn("Pending Deliveries: 1", output)
        self.assertIn("Pending Billing: 2", output)
        self.assertIn("Pending Delivery Rate: 33.33%", output)
        self.assertIn(
            "Delivery Attention Level: MODERATE",
            output
        )

    def test_unknown_status_warning(self):
        orders = [
            make_order(1, 100, "Unrecognized Status")
        ]

        output = capture_report(
            analyze_business_health, orders
        )

        self.assertIn(
            "Delivery Attention Level: UNKNOWN",
            output
        )

    def test_empty_sales_report(self):
        output = capture_report(
            analyze_sales_orders, []
        )

        self.assertIn(
            "No eligible Sales Orders available.",
            output
        )

    def test_empty_customer_report(self):
        output = capture_report(
            analyze_customers, []
        )

        self.assertIn(
            "No eligible customer data available.",
            output
        )

    def test_empty_health_report(self):
        output = capture_report(
            analyze_business_health, []
        )

        self.assertIn(
            "Delivery Attention Level: NO DATA",
            output
        )

    def test_all_orders_excluded(self):
        orders = [
            make_order(1, 100, "Cancelled"),
            make_order(2, 200, "Draft"),
        ]

        result = generate_business_metrics(orders)

        self.assertIsNone(
            result["sales"]["highest_value_order"]
        )

        self.assertEqual(
            result["sales"]["total_orders"], 0
        )

    def test_scope_display(self):
        for report in [
            analyze_sales_orders,
            analyze_customers,
            analyze_business_health,
        ]:
            with self.subTest(report=report.__name__):
                output = capture_report(
                    report, self.orders
                )

                self.assertIn("Company: Demo Company", output)
                self.assertIn("Currency: NPR", output)

    def test_mixed_currency_rejected_by_all_reports(self):
        orders = [
            make_order(1, 100, "Completed"),
            make_order(2, 200, "Completed"),
        ]

        orders[1]["currency"] = "USD"

        for report in [
            analyze_sales_orders,
            analyze_customers,
            analyze_business_health,
        ]:
            with self.subTest(report=report.__name__):
                with self.assertRaises(DatasetScopeError):
                    capture_report(report, orders)


if __name__ == "__main__":
    unittest.main()

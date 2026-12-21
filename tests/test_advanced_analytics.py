import json
import unittest
from copy import deepcopy

from analytics_engine import (
    generate_business_metrics,
    AnalyticsValidationError,
)
from financial_values import FinancialValueError


def make_order(name="SO-001", **changes):
    order = {
        "name": name,
        "customer": "Demo Customer",
        "grand_total": "100.25",
        "status": "Completed",
    }

    order.update(changes)
    return order


class TestAdvancedAnalytics(unittest.TestCase):

    def test_decimal_calculation_accuracy(self):
        orders = [
            make_order("SO-001", grand_total=0.1),
            make_order("SO-002", grand_total=0.2),
        ]

        result = generate_business_metrics(orders)

        self.assertEqual(
            result["sales"]["total_order_value"], 0.3
        )
        self.assertEqual(
            result["sales"]["completed_value"], 0.3
        )
        self.assertEqual(
            result["customers"]["rankings"][0]["total_value"],
            0.3,
        )

    def test_duplicate_order_rejected(self):
        with self.assertRaises(AnalyticsValidationError):
            generate_business_metrics([
                make_order(),
                make_order(),
            ])

    def test_duplicate_with_whitespace_rejected(self):
        with self.assertRaises(AnalyticsValidationError):
            generate_business_metrics([
                make_order("SO-001"),
                make_order(" SO-001 "),
            ])

    def test_invalid_dataset_rejected(self):
        for value in [None, {}, "invalid", 100]:
            with self.subTest(value=value):
                with self.assertRaises(AnalyticsValidationError):
                    generate_business_metrics(value)

    def test_invalid_record_rejected(self):
        for value in [None, [], "invalid", 100]:
            with self.subTest(value=value):
                with self.assertRaises(AnalyticsValidationError):
                    generate_business_metrics([value])

    def test_missing_required_fields(self):
        for field in ["name", "customer", "status"]:
            with self.subTest(field=field):
                order = make_order()
                del order[field]

                with self.assertRaises(AnalyticsValidationError):
                    generate_business_metrics([order])

    def test_invalid_required_fields(self):
        for field in ["name", "customer", "status"]:
            for value in [None, "", "   ", 100]:
                with self.subTest(field=field, value=value):
                    order = make_order()
                    order[field] = value

                    with self.assertRaises(AnalyticsValidationError):
                        generate_business_metrics([order])

    def test_invalid_financial_amounts(self):
        for value in [-1, "NaN", "Infinity", True, None]:
            with self.subTest(value=value):
                with self.assertRaises(FinancialValueError):
                    generate_business_metrics([
                        make_order(grand_total=value)
                    ])

    def test_missing_amount_rejected(self):
        order = make_order()
        del order["grand_total"]

        with self.assertRaises(FinancialValueError):
            generate_business_metrics([order])

    def test_zero_amount_accepted(self):
        result = generate_business_metrics([
            make_order(grand_total=0)
        ])

        self.assertEqual(
            result["sales"]["total_order_value"], 0
        )

    def test_deterministic_customer_ranking(self):
        orders = [
            make_order("SO-001", customer="Customer B"),
            make_order("SO-002", customer="Customer A"),
        ]

        result = generate_business_metrics(orders)

        self.assertEqual(
            result["customers"]["top_customer"],
            "Customer A",
        )

        self.assertEqual(
            result,
            generate_business_metrics(list(reversed(orders))),
        )

    def test_original_records_not_modified(self):
        orders = [
            make_order(
                customer=" Demo Customer ",
                grand_total="100.2500000",
            )
        ]

        original = deepcopy(orders)

        generate_business_metrics(orders)

        self.assertEqual(orders, original)

    def test_json_serialization_compatibility(self):
        result = generate_business_metrics([make_order()])

        serialized = json.dumps(result, allow_nan=False)
        restored = json.loads(serialized)

        self.assertEqual(restored, result)

    def test_unsafe_numeric_conversion_rejected(self):
        with self.assertRaises(AnalyticsValidationError):
            generate_business_metrics([
                make_order(
                    grand_total="999999999999.999999"
                )
            ])

    def test_required_field_normalization(self):
        result = generate_business_metrics([
            make_order(
                customer=" Demo Customer ",
                status=" Completed ",
            )
        ])

        self.assertEqual(
            result["customers"]["top_customer"],
            "Demo Customer",
        )
        self.assertEqual(
            result["sales"]["completed_orders"], 1
        )


if __name__ == "__main__":
    unittest.main()

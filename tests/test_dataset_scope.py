import unittest

from dataset_scope import DatasetScopeError
from analytics_engine import generate_business_metrics


def make_order(number, **changes):
    order = {
        "name": f"SO-{number:03d}",
        "customer": "Demo Customer",
        "grand_total": 100,
        "status": "Completed",
        "company": "Demo Company",
        "currency": "NPR",
    }
    order.update(changes)
    return order


class TestDatasetScope(unittest.TestCase):

    def test_same_company_and_currency(self):
        result = generate_business_metrics([
            make_order(1),
            make_order(2),
        ])

        self.assertEqual(
            result["sales"]["total_order_value"], 200
        )
        self.assertEqual(result["dataset_scope"], {
            "company": "Demo Company",
            "currency": "NPR",
            "scope_verified": True,
        })

    def test_mixed_currencies_rejected(self):
        with self.assertRaises(DatasetScopeError):
            generate_business_metrics([
                make_order(1),
                make_order(2, currency="USD"),
            ])

    def test_mixed_companies_rejected(self):
        with self.assertRaises(DatasetScopeError):
            generate_business_metrics([
                make_order(1),
                make_order(2, company="Other Company"),
            ])

    def test_missing_company(self):
        order = make_order(1)
        del order["company"]

        with self.assertRaises(DatasetScopeError):
            generate_business_metrics([order])

    def test_missing_currency(self):
        order = make_order(1)
        del order["currency"]

        with self.assertRaises(DatasetScopeError):
            generate_business_metrics([order])

    def test_invalid_company(self):
        for value in [None, "", "   ", 123, True]:
            with self.subTest(value=value):
                with self.assertRaises(DatasetScopeError):
                    generate_business_metrics([
                        make_order(1, company=value)
                    ])

    def test_invalid_currency(self):
        for value in [None, "", "NP", "NPRR", "123", 123]:
            with self.subTest(value=value):
                with self.assertRaises(DatasetScopeError):
                    generate_business_metrics([
                        make_order(1, currency=value)
                    ])

    def test_currency_normalization(self):
        result = generate_business_metrics([
            make_order(1, currency=" npr "),
            make_order(2, currency="NPR"),
        ])

        self.assertEqual(
            result["dataset_scope"]["currency"], "NPR"
        )

    def test_company_normalization(self):
        result = generate_business_metrics([
            make_order(1, company=" Demo Company "),
            make_order(2),
        ])

        self.assertEqual(
            result["dataset_scope"]["company"],
            "Demo Company",
        )

    def test_legacy_dataset(self):
        order = make_order(1)
        del order["company"]
        del order["currency"]

        result = generate_business_metrics([order])

        self.assertFalse(
            result["dataset_scope"]["scope_verified"]
        )
        self.assertIsNone(
            result["dataset_scope"]["currency"]
        )

    def test_partial_scope_rejected(self):
        order = make_order(2)
        del order["company"]
        del order["currency"]

        with self.assertRaises(DatasetScopeError):
            generate_business_metrics([
                make_order(1), order
            ])

    def test_empty_dataset(self):
        result = generate_business_metrics([])

        self.assertEqual(result["dataset_scope"], {
            "company": None,
            "currency": None,
            "scope_verified": False,
        })


if __name__ == "__main__":
    unittest.main()

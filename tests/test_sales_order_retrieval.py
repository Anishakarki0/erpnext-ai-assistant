import json
import os
import unittest
from unittest.mock import Mock, patch

from erpnext_connector import (
    ERPNextConnector,
    ERPNextConnectorError
)


class TestSalesOrderRetrieval(unittest.TestCase):

    def setUp(self):
        config = {
            "ERPNEXT_BASE_URL": "https://erp.example.com",
            "ERPNEXT_API_KEY": "dummy-test-key",
            "ERPNEXT_API_SECRET": "dummy-test-secret"
        }

        env_patch = patch.dict(
            os.environ, config, clear=True
        )
        env_patch.start()
        self.addCleanup(env_patch.stop)

        request_patch = patch(
            "erpnext_connector.requests.get"
        )
        self.mock_get = request_patch.start()
        self.addCleanup(request_patch.stop)

        self.connector = ERPNextConnector()

    def make_order(self, order_id="SO-DEMO-001", **changes):
        row = {
            "name": order_id,
            "customer": "Demo Customer",
            "grand_total": 15000,
            "status": "To Deliver",
            "company": "Demo Company",
            "currency": "NPR",
            "transaction_date": "2026-12-15",
            "docstatus": 1
        }

        row.update(changes)
        return row

    def response(self, rows, status=200):
        result = Mock()
        result.status_code = status
        result.json.return_value = {"data": rows}
        return result

    def retrieve(self, **changes):
        options = {
            "company": "Demo Company",
            "currency": "NPR",
            "from_date": "2026-12-01",
            "to_date": "2026-12-31",
            "page_size": 100
        }

        options.update(changes)

        return self.connector.get_sales_orders(**options)

    def test_successful_retrieval(self):
        self.mock_get.return_value = self.response([
            self.make_order(),
            self.make_order(
                "SO-DEMO-002",
                grand_total=25000,
                status="Completed"
            )
        ])

        orders = self.retrieve()

        self.assertEqual(len(orders), 2)
        self.assertEqual(
            sum(row["grand_total"] for row in orders),
            40000
        )
        self.assertEqual(orders[0]["currency"], "NPR")

    def test_request_filters(self):
        self.mock_get.return_value = self.response([])

        self.retrieve()

        params = self.mock_get.call_args.kwargs["params"]
        filters = json.loads(params["filters"])

        self.assertEqual(filters, [
            ["company", "=", "Demo Company"],
            ["currency", "=", "NPR"],
            ["docstatus", "=", 1],
            ["transaction_date", ">=", "2026-12-01"],
            ["transaction_date", "<=", "2026-12-31"]
        ])

        self.assertEqual(params["order_by"], "name asc")
        self.assertEqual(params["limit_start"], 0)
        self.assertEqual(params["limit_page_length"], 100)

    def test_secure_request(self):
        self.mock_get.return_value = self.response([])

        self.retrieve()

        call = self.mock_get.call_args

        self.assertEqual(
            call.args[0],
            "https://erp.example.com/api/resource/Sales Order"
        )
        self.assertTrue(call.kwargs["verify"])
        self.assertFalse(call.kwargs["allow_redirects"])
        self.assertEqual(call.kwargs["timeout"], (5, 30))

    def test_pagination(self):
        self.mock_get.side_effect = [
            self.response([
                self.make_order("SO-001"),
                self.make_order("SO-002")
            ]),
            self.response([
                self.make_order("SO-003")
            ])
        ]

        orders = self.retrieve(page_size=2)

        self.assertEqual(len(orders), 3)
        self.assertEqual(self.mock_get.call_count, 2)

        offsets = [
            call.kwargs["params"]["limit_start"]
            for call in self.mock_get.call_args_list
        ]

        self.assertEqual(offsets, [0, 2])

    def test_exact_page_boundary(self):
        self.mock_get.side_effect = [
            self.response([self.make_order()]),
            self.response([])
        ]

        self.assertEqual(
            len(self.retrieve(page_size=1)), 1
        )
        self.assertEqual(self.mock_get.call_count, 2)

    def test_empty_dataset(self):
        self.mock_get.return_value = self.response([])
        self.assertEqual(self.retrieve(), [])

    def test_invalid_company(self):
        for company in ("", " ", None, 123):
            with self.subTest(company=company):
                with self.assertRaises(ERPNextConnectorError):
                    self.retrieve(company=company)

        self.mock_get.assert_not_called()

    def test_invalid_currency(self):
        for currency in ("", "US", "123", None, "USDD"):
            with self.subTest(currency=currency):
                with self.assertRaises(ERPNextConnectorError):
                    self.retrieve(currency=currency)

        self.mock_get.assert_not_called()

    def test_currency_normalization(self):
        self.mock_get.return_value = self.response([
            self.make_order()
        ])

        orders = self.retrieve(currency="npr")
        self.assertEqual(orders[0]["currency"], "NPR")

    def test_invalid_dates(self):
        for value in (
            "", None, "invalid", "2026-02-30", "20261201"
        ):
            with self.subTest(value=value):
                with self.assertRaises(ERPNextConnectorError):
                    self.retrieve(from_date=value)

        self.mock_get.assert_not_called()

    def test_reversed_date_range(self):
        with self.assertRaisesRegex(
            ERPNextConnectorError, "Invalid date range"
        ):
            self.retrieve(from_date="2027-01-01")

        self.mock_get.assert_not_called()

    def test_invalid_page_size(self):
        for size in (0, -1, 501, True, 1.5, None):
            with self.subTest(size=size):
                with self.assertRaises(ERPNextConnectorError):
                    self.retrieve(page_size=size)

        self.mock_get.assert_not_called()

    def test_invalid_record_scope(self):
        cases = [
            {"company": "Other Company"},
            {"currency": "USD"},
            {"docstatus": 0},
            {"docstatus": 2},
            {"docstatus": True},
            {"status": "Cancelled"},
            {"status": "Draft"}
        ]

        for changes in cases:
            with self.subTest(changes=changes):
                self.mock_get.return_value = self.response([
                    self.make_order(**changes)
                ])

                with self.assertRaisesRegex(
                    ERPNextConnectorError,
                    "outside requested scope"
                ):
                    self.retrieve()

    def test_invalid_amounts(self):
        for amount in (
            -100, "NaN", "Infinity", True, "abc", None
        ):
            with self.subTest(amount=amount):
                self.mock_get.return_value = self.response([
                    self.make_order(grand_total=amount)
                ])

                with self.assertRaisesRegex(
                    ERPNextConnectorError,
                    "Invalid Sales Order amount"
                ):
                    self.retrieve()

    def test_zero_amount_allowed(self):
        self.mock_get.return_value = self.response([
            self.make_order(grand_total=0)
        ])

        self.assertEqual(
            self.retrieve()[0]["grand_total"], 0
        )

    def test_missing_required_fields(self):
        for field in (
            "name", "customer", "status", "transaction_date"
        ):
            with self.subTest(field=field):
                self.mock_get.return_value = self.response([
                    self.make_order(**{field: None})
                ])

                with self.assertRaisesRegex(
                    ERPNextConnectorError,
                    "Missing or invalid Sales Order field"
                ):
                    self.retrieve()

    def test_invalid_record_date(self):
        self.mock_get.return_value = self.response([
            self.make_order(transaction_date="invalid")
        ])

        with self.assertRaisesRegex(
            ERPNextConnectorError, "Invalid Sales Order date"
        ):
            self.retrieve()

    def test_record_outside_date_range(self):
        self.mock_get.return_value = self.response([
            self.make_order(transaction_date="2026-11-30")
        ])

        with self.assertRaisesRegex(
            ERPNextConnectorError,
            "outside requested date range"
        ):
            self.retrieve()

    def test_duplicate_orders(self):
        self.mock_get.return_value = self.response([
            self.make_order(),
            self.make_order()
        ])

        with self.assertRaisesRegex(
            ERPNextConnectorError, "Duplicate Sales Order"
        ):
            self.retrieve()

    def test_duplicate_across_pages(self):
        self.mock_get.side_effect = [
            self.response([self.make_order()]),
            self.response([self.make_order()])
        ]

        with self.assertRaisesRegex(
            ERPNextConnectorError, "Duplicate Sales Order"
        ):
            self.retrieve(page_size=1)

    def test_invalid_response_data(self):
        for rows in (None, {}, "invalid"):
            with self.subTest(rows=rows):
                self.mock_get.return_value = self.response(rows)

                with self.assertRaisesRegex(
                    ERPNextConnectorError,
                    "Invalid Sales Order response"
                ):
                    self.retrieve()

    def test_invalid_record_structure(self):
        self.mock_get.return_value = self.response(["invalid"])

        with self.assertRaisesRegex(
            ERPNextConnectorError, "Invalid Sales Order record"
        ):
            self.retrieve()

    def test_oversized_page(self):
        self.mock_get.return_value = self.response([
            self.make_order("SO-001"),
            self.make_order("SO-002")
        ])

        with self.assertRaisesRegex(
            ERPNextConnectorError,
            "Invalid Sales Order response"
        ):
            self.retrieve(page_size=1)

    def test_pagination_limit(self):
        self.mock_get.side_effect = [
            self.response([
                self.make_order(f"SO-{index:03d}")
            ])
            for index in range(100)
        ]

        with self.assertRaisesRegex(
            ERPNextConnectorError, "pagination limit reached"
        ):
            self.retrieve(page_size=1)

        self.assertEqual(self.mock_get.call_count, 100)

    def test_permission_denied(self):
        self.mock_get.return_value = self.response(
            [], status=403
        )

        with self.assertRaisesRegex(
            ERPNextConnectorError, "permission denied"
        ):
            self.retrieve()


if __name__ == "__main__":
    unittest.main()

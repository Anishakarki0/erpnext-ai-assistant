import io
import os
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch, Mock

import assistant

from data_loader import DataLoadError
from privacy_policy import DataSource


class TestERPNextIntegration(unittest.TestCase):

    def setUp(self):
        self.settings = {
            "BUSINESS_DATA_SOURCE": "erpnext",
            "AI_PROVIDER": "mock",
            "ERPNEXT_BASE_URL": "https://erp.example.invalid",
            "ERPNEXT_API_KEY": "test-key",
            "ERPNEXT_API_SECRET": "test-secret",
            "ERPNEXT_COMPANY": "Demo Company",
            "ERPNEXT_CURRENCY": "NPR",
            "ERPNEXT_FROM_DATE": "2026-12-01",
            "ERPNEXT_TO_DATE": "2026-12-31",
        }

        self.order = {
            "name": "TEST-SO-001",
            "customer": "Synthetic Customer",
            "grand_total": 25000,
            "status": "To Deliver",
            "company": "Demo Company",
            "currency": "NPR",
            "transaction_date": "2026-12-15",
            "docstatus": 1,
        }

        environment = patch.dict(
            os.environ, self.settings, clear=True
        )

        environment.start()
        self.addCleanup(environment.stop)

        network = patch("erpnext_connector.requests.get")
        self.http = network.start()
        self.addCleanup(network.stop)

    def response(self, payload, status=200):
        response = Mock()
        response.status_code = status
        response.json.return_value = payload
        return response

    def configure_response(self, rows):
        self.http.side_effect = [
            self.response({"message": "test-user"}),
            self.response({"data": rows}),
        ]

    def capture(self, function, *args):
        output = io.StringIO()

        with redirect_stdout(output):
            function(*args)

        return output.getvalue()

    def test_explicit_erpnext_source(self):
        self.assertIs(
            assistant.get_data_source(),
            DataSource.ERPNEXT,
        )

    def test_explicit_demo_source(self):
        os.environ["BUSINESS_DATA_SOURCE"] = "demo"

        self.assertIs(
            assistant.get_data_source(),
            DataSource.DEMO,
        )

        self.assertEqual(
            len(assistant.load_business_data()), 4
        )

        self.http.assert_not_called()

    def test_explicit_csv_source(self):
        os.environ["BUSINESS_DATA_SOURCE"] = "csv"

        self.assertIs(
            assistant.get_data_source(),
            DataSource.CSV,
        )

    def test_normalized_source(self):
        os.environ["BUSINESS_DATA_SOURCE"] = " ERPNext "

        self.assertIs(
            assistant.get_data_source(),
            DataSource.ERPNEXT,
        )

    def test_invalid_source_rejected(self):
        os.environ["BUSINESS_DATA_SOURCE"] = "unknown"

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

        self.http.assert_not_called()

    def test_blank_source_rejected(self):
        os.environ["BUSINESS_DATA_SOURCE"] = ""

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

        self.http.assert_not_called()

    def test_missing_csv_filename(self):
        os.environ["BUSINESS_DATA_SOURCE"] = "csv"

        with self.assertRaisesRegex(
            DataLoadError, "SALES_CSV_FILE"
        ):
            assistant.load_business_data()

        self.http.assert_not_called()

    def test_missing_erpnext_settings(self):
        required = (
            "ERPNEXT_COMPANY",
            "ERPNEXT_CURRENCY",
            "ERPNEXT_FROM_DATE",
            "ERPNEXT_TO_DATE",
        )

        for name in required:
            with self.subTest(setting=name):
                original = os.environ.pop(name)

                try:
                    with self.assertRaisesRegex(
                        DataLoadError, name
                    ):
                        assistant.load_business_data()
                finally:
                    os.environ[name] = original

        self.http.assert_not_called()

    def test_invalid_currency(self):
        os.environ["ERPNEXT_CURRENCY"] = "123"

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

        self.http.assert_not_called()

    def test_invalid_date(self):
        os.environ["ERPNEXT_FROM_DATE"] = "2026-02-30"

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

        self.http.assert_not_called()

    def test_reversed_date_range(self):
        os.environ["ERPNEXT_FROM_DATE"] = "2027-01-01"

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

        self.http.assert_not_called()

    def test_successful_erpnext_retrieval(self):
        self.configure_response([self.order])

        orders = assistant.load_business_data()

        self.assertEqual(len(orders), 1)
        self.assertEqual(
            orders[0]["grand_total"], 25000
        )
        self.assertEqual(
            orders[0]["company"], "Demo Company"
        )
        self.assertEqual(
            orders[0]["currency"], "NPR"
        )
        self.assertEqual(self.http.call_count, 2)

    def test_request_scope_and_security(self):
        self.configure_response([self.order])

        assistant.load_business_data()

        request = self.http.call_args_list[1]

        self.assertTrue(
            request.args[0].endswith(
                "/api/resource/Sales Order"
            )
        )

        options = request.kwargs

        self.assertTrue(options["verify"])
        self.assertFalse(options["allow_redirects"])

        filters = json.loads(
            options["params"]["filters"]
        )

        self.assertIn(
            ["company", "=", "Demo Company"], filters
        )
        self.assertIn(
            ["currency", "=", "NPR"], filters
        )
        self.assertIn(
            ["docstatus", "=", 1], filters
        )
        self.assertIn(
            ["transaction_date", ">=", "2026-12-01"],
            filters,
        )
        self.assertIn(
            ["transaction_date", "<=", "2026-12-31"],
            filters,
        )

    def test_empty_erpnext_dataset(self):
        self.configure_response([])

        self.assertEqual(
            assistant.load_business_data(), []
        )

    def test_authentication_failure(self):
        self.http.return_value = self.response({}, 401)

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

        self.http.assert_called_once()

    def test_guest_authentication_rejected(self):
        self.http.return_value = self.response({
            "message": "Guest"
        })

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

        self.http.assert_called_once()

    def test_sales_order_permission_denied(self):
        self.http.side_effect = [
            self.response({"message": "test-user"}),
            self.response({}, 403),
        ]

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

    def test_wrong_company_rejected(self):
        row = dict(self.order, company="Other Company")

        self.configure_response([row])

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

    def test_wrong_currency_rejected(self):
        row = dict(self.order, currency="USD")

        self.configure_response([row])

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

    def test_outside_date_range_rejected(self):
        row = dict(
            self.order, transaction_date="2026-11-30"
        )

        self.configure_response([row])

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

    def test_invalid_amount_rejected(self):
        row = dict(self.order, grand_total=-100)

        self.configure_response([row])

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

    def test_duplicate_orders_rejected(self):
        self.configure_response([
            self.order, dict(self.order)
        ])

        with self.assertRaises(DataLoadError):
            assistant.load_business_data()

    def test_local_erpnext_summary(self):
        self.configure_response([self.order])

        output = self.capture(
            assistant.run_ai_assistant
        )

        self.assertIn("25,000.00", output)
        self.assertIn("erpnext", output)
        self.assertIn("not generative AI", output)

    def test_external_ai_blocked_for_erpnext(self):
        for provider in ("openai", "gemini"):
            with self.subTest(provider=provider):
                os.environ["AI_PROVIDER"] = provider

                with patch(
                    "assistant.ask_demo_question"
                ) as demo:
                    with patch(
                        "assistant.ask_business_question"
                    ) as local:
                        output = self.capture(
                            assistant.run_ai_assistant
                        )

                        demo.assert_not_called()
                        local.assert_not_called()

                        self.assertIn("disabled", output)

        self.http.assert_not_called()

    def test_failed_erpnext_never_falls_back_to_demo(self):
        self.http.return_value = self.response({}, 500)

        with patch(
            "assistant.get_demo_orders"
        ) as demo:
            with self.assertRaises(DataLoadError):
                assistant.load_business_data()

            demo.assert_not_called()


if __name__ == "__main__":
    unittest.main()

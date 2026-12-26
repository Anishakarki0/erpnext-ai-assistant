import io
import os
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import assistant

from ai_provider import AIProviderError
from data_loader import DataLoadError
from privacy_policy import DataSource, get_demo_orders


class TestAssistantWorkflow(unittest.TestCase):

    def capture(self, function, *args):
        output = io.StringIO()

        with redirect_stdout(output):
            result = function(*args)

        return result, output.getvalue()

    def test_default_demo_source(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIs(
                assistant.get_data_source(),
                DataSource.DEMO,
            )

    def test_custom_csv_source(self):
        with patch.dict(os.environ, {
            "SALES_CSV_FILE": "private.csv"
        }, clear=True):
            self.assertIs(
                assistant.get_data_source(),
                DataSource.CSV,
            )

    def test_demo_data_loading(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch("assistant.load_csv_orders") as loader:
                self.assertEqual(
                    assistant.load_business_data(),
                    get_demo_orders(),
                )

                loader.assert_not_called()

    def test_demo_data_isolation(self):
        with patch.dict(os.environ, {}, clear=True):
            orders = assistant.load_business_data()
            orders.clear()

            self.assertEqual(
                len(assistant.load_business_data()), 4
            )

    def test_csv_data_loading(self):
        with patch.dict(os.environ, {
            "SALES_CSV_FILE": "private.csv"
        }, clear=True):
            with patch(
                "assistant.load_csv_orders",
                return_value=[],
            ) as loader:
                self.assertEqual(
                    assistant.load_business_data(), []
                )

                loader.assert_called_once_with(
                    Path("private.csv")
                )

    def test_all_demo_question_selections(self):
        options = tuple(
            assistant.APPROVED_DEMO_QUESTIONS
        )

        for index, expected in enumerate(options, 1):
            with self.subTest(index=index):
                with patch(
                    "builtins.input",
                    return_value=str(index),
                ):
                    result, _ = self.capture(
                        assistant.select_demo_question
                    )

                    self.assertEqual(result, expected)

    def test_demo_question_cancel(self):
        with patch("builtins.input", return_value="0"):
            result, _ = self.capture(
                assistant.select_demo_question
            )

            self.assertIsNone(result)

    def test_invalid_demo_question(self):
        with patch("builtins.input", return_value="99"):
            result, output = self.capture(
                assistant.select_demo_question
            )

            self.assertIsNone(result)
            self.assertIn("Invalid", output)

    def test_confidential_question_not_echoed(self):
        secret = "PRIVATE-CUSTOMER-SECRET"

        with patch("builtins.input", return_value=secret):
            result, output = self.capture(
                assistant.select_demo_question
            )

            self.assertIsNone(result)
            self.assertNotIn(secret, output)

    def test_external_demo_workflow(self):
        for provider in ("openai", "gemini"):
            with self.subTest(provider=provider):
                with patch.dict(os.environ, {
                    "AI_PROVIDER": provider
                }, clear=True):
                    with patch(
                        "builtins.input",
                        return_value="1",
                    ):
                        with patch(
                            "assistant.ask_demo_question",
                            return_value="Demo response",
                        ) as ask:
                            with patch(
                                "assistant.load_business_data"
                            ) as loader:
                                _, output = self.capture(
                                    assistant.run_ai_assistant
                                )

                                ask.assert_called_once_with(
                                    "sales"
                                )
                                loader.assert_not_called()

                                self.assertIn(
                                    "Demo response", output
                                )

    def test_private_csv_external_ai_blocked(self):
        for provider in ("openai", "gemini"):
            with self.subTest(provider=provider):
                with patch.dict(os.environ, {
                    "AI_PROVIDER": provider,
                    "SALES_CSV_FILE": "private.csv",
                }, clear=True):
                    with patch(
                        "assistant.ask_demo_question"
                    ) as demo:
                        with patch(
                            "assistant.ask_business_question"
                        ) as local:
                            with patch(
                                "assistant.load_business_data"
                            ) as loader:
                                with patch(
                                    "builtins.input"
                                ) as user_input:
                                    _, output = self.capture(
                                        assistant.run_ai_assistant
                                    )

                                    demo.assert_not_called()
                                    local.assert_not_called()
                                    loader.assert_not_called()
                                    user_input.assert_not_called()

                                    self.assertIn(
                                        "disabled", output
                                    )

    def test_local_demo_summary(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch("builtins.input") as user_input:
                _, output = self.capture(
                    assistant.run_ai_assistant
                )

                user_input.assert_not_called()

                self.assertIn("62,000.00", output)
                self.assertIn("MOCK", output)
                self.assertIn("not generative AI", output)

    def test_local_csv_summary(self):
        orders = [{
            "name": "PRIVATE-001",
            "customer": "Private Customer",
            "grand_total": 987654,
            "status": "Completed",
        }]

        with patch.dict(os.environ, {
            "AI_PROVIDER": "mock",
            "SALES_CSV_FILE": "private.csv",
        }, clear=True):
            with patch(
                "assistant.load_csv_orders",
                return_value=orders,
            ):
                _, output = self.capture(
                    assistant.run_ai_assistant
                )

                self.assertIn("987,654.00", output)
                self.assertIn("csv", output)

    def test_invalid_provider_configuration(self):
        with patch.dict(os.environ, {
            "AI_PROVIDER": "invalid"
        }, clear=True):
            with patch(
                "assistant.load_business_data"
            ) as loader:
                _, output = self.capture(
                    assistant.run_ai_assistant
                )

                loader.assert_not_called()

                self.assertIn(
                    "Invalid AI provider", output
                )

    def test_cancelled_demo_does_not_call_provider(self):
        with patch.dict(os.environ, {
            "AI_PROVIDER": "gemini"
        }, clear=True):
            with patch(
                "builtins.input", return_value="0"
            ):
                with patch(
                    "assistant.ask_demo_question"
                ) as ask:
                    self.capture(
                        assistant.run_ai_assistant
                    )

                    ask.assert_not_called()

    def test_provider_error_handled(self):
        with patch.dict(os.environ, {
            "AI_PROVIDER": "gemini"
        }, clear=True):
            with patch(
                "builtins.input", return_value="1"
            ):
                with patch(
                    "assistant.ask_demo_question",
                    side_effect=AIProviderError(
                        "Simulated failure"
                    ),
                ):
                    _, output = self.capture(
                        assistant.run_ai_assistant
                    )

                    self.assertIn(
                        "AI provider error", output
                    )

    def test_data_loading_error_handled(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch(
                "assistant.load_business_data",
                side_effect=DataLoadError(
                    "Unable to load dataset"
                ),
            ):
                _, output = self.capture(
                    assistant.run_ai_assistant
                )

                self.assertIn(
                    "Unable to load business data", output
                )

    def test_invalid_business_data_handled(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch(
                "assistant.load_business_data",
                side_effect=ValueError("Invalid data"),
            ):
                _, output = self.capture(
                    assistant.run_ai_assistant
                )

                self.assertIn(
                    "Unable to analyze", output
                )

    def test_report_workflow(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch(
                "assistant.load_business_data",
                return_value=get_demo_orders(),
            ):
                with patch(
                    "assistant.analyze_sales_orders"
                ) as report:
                    self.capture(
                        assistant.run_analysis, report
                    )

                    report.assert_called_once_with(
                        get_demo_orders()
                    )

    def test_main_menu_exit(self):
        with patch("builtins.input", return_value="5"):
            _, output = self.capture(assistant.main)

            self.assertIn("Thank you", output)


if __name__ == "__main__":
    unittest.main()

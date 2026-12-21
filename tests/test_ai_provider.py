import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from ai_provider import (
    get_provider,
    ask_business_question,
    MockProvider,
    OpenAIProvider,
    AIProviderError
)


class TestAIProvider(unittest.TestCase):

    def setUp(self):
        self.config = {
            "AI_PROVIDER": "openai",
            "OPENAI_API_KEY": "test-only-key",
            "OPENAI_MODEL": "test-model"
        }

        self.orders = [
            {
                "name": "DEMO-001",
                "customer": "Demo Customer",
                "grand_total": 25000,
                "status": "To Deliver"
            }
        ]

    def test_default_provider(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsInstance(get_provider(), MockProvider)

    def test_explicit_mock_provider(self):
        with patch.dict(os.environ, {
            "AI_PROVIDER": "mock"
        }, clear=True):
            self.assertIsInstance(get_provider(), MockProvider)

    def test_missing_api_key(self):
        with patch.dict(os.environ, {
            "AI_PROVIDER": "openai"
        }, clear=True):
            with self.assertRaisesRegex(
                AIProviderError, "OPENAI_API_KEY"
            ):
                get_provider()

    def test_missing_model(self):
        with patch.dict(os.environ, {
            "AI_PROVIDER": "openai",
            "OPENAI_API_KEY": "test-only-key"
        }, clear=True):
            with self.assertRaisesRegex(
                AIProviderError, "OPENAI_MODEL"
            ):
                get_provider()

    def test_invalid_provider(self):
        with patch.dict(os.environ, {
            "AI_PROVIDER": "invalid"
        }, clear=True):
            with self.assertRaises(AIProviderError):
                get_provider()

    def test_openai_initialization(self):
        with patch.dict(os.environ, self.config, clear=True):
            provider = get_provider()
            self.assertIsInstance(provider, OpenAIProvider)
            self.assertEqual(provider.model, "test-model")

    def test_successful_response(self):
        with patch.dict(os.environ, self.config, clear=True):
            with patch("openai.OpenAI") as client:
                api = client.return_value.responses.create

                api.return_value = SimpleNamespace(
                    output_text="Review pending deliveries."
                )

                answer = ask_business_question(
                    "Analyze my business", self.orders
                )

                self.assertEqual(
                    answer, "Review pending deliveries."
                )

                request = api.call_args.kwargs

                self.assertEqual(request["model"], "test-model")
                self.assertIn("business_metrics", request["input"])
                self.assertIn("Analyze my business", request["input"])
                self.assertFalse(request["store"])

    def test_empty_response(self):
        with patch.dict(os.environ, self.config, clear=True):
            with patch("openai.OpenAI") as client:
                client.return_value.responses.create.return_value = (
                    SimpleNamespace(output_text="")
                )

                with self.assertRaisesRegex(
                    AIProviderError, "empty response"
                ):
                    ask_business_question("Analyze sales", self.orders)

    def test_timeout(self):
        with patch.dict(os.environ, self.config, clear=True):
            with patch("openai.OpenAI") as client:
                client.return_value.responses.create.side_effect = (
                    TimeoutError("Simulated timeout")
                )

                with self.assertRaisesRegex(
                    AIProviderError, "TimeoutError"
                ):
                    ask_business_question("Analyze sales", self.orders)

    def test_api_failure(self):
        with patch.dict(os.environ, self.config, clear=True):
            with patch("openai.OpenAI") as client:
                client.return_value.responses.create.side_effect = (
                    RuntimeError("Simulated failure")
                )

                with self.assertRaisesRegex(
                    AIProviderError, "RuntimeError"
                ):
                    ask_business_question("Analyze sales", self.orders)


if __name__ == "__main__":
    unittest.main()

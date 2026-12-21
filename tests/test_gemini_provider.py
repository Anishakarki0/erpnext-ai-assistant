import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from ai_provider import (
    GeminiProvider,
    AIProviderError,
    get_provider,
    ask_business_question
)


class TestGeminiProvider(unittest.TestCase):

    def setUp(self):
        self.settings = {
            "AI_PROVIDER": "gemini",
            "GEMINI_API_KEY": "dummy-test-key",
            "GEMINI_MODEL": "test-model"
        }

        self.orders = [{
            "name": "DEMO-0001",
            "customer": "Demo Customer",
            "grand_total": 12000,
            "status": "Completed"
        }]

        env_patch = patch.dict(
            os.environ, self.settings, clear=True
        )
        env_patch.start()
        self.addCleanup(env_patch.stop)

        client_patch = patch("google.genai.Client")
        self.mock_client = client_patch.start()
        self.addCleanup(client_patch.stop)

        self.generate = (
            self.mock_client.return_value
            .__enter__.return_value.models.generate_content
        )

    def test_missing_api_key(self):
        os.environ.pop("GEMINI_API_KEY")
        with self.assertRaisesRegex(
            AIProviderError, "GEMINI_API_KEY"
        ):
            get_provider()

    def test_missing_model(self):
        os.environ.pop("GEMINI_MODEL")
        with self.assertRaisesRegex(
            AIProviderError, "GEMINI_MODEL"
        ):
            get_provider()

    def test_provider_initialization(self):
        provider = get_provider()
        self.assertIsInstance(provider, GeminiProvider)
        self.assertEqual(provider.model, "test-model")

    def test_successful_response(self):
        self.generate.return_value = SimpleNamespace(
            text="Business analysis successful."
        )

        result = ask_business_question(
            "Analyze sales", self.orders
        )

        self.assertEqual(
            result, "Business analysis successful."
        )

        args = self.generate.call_args.kwargs
        payload = json.loads(args["contents"])

        self.assertEqual(args["model"], "test-model")
        self.assertEqual(
            payload["business_metrics"]["sales"]["total_order_value"],
            12000
        )
        self.assertEqual(
            payload["user_question"], "Analyze sales"
        )
        self.assertTrue(args["config"].system_instruction)
        self.assertEqual(args["config"].max_output_tokens, 1000)

    def test_empty_response(self):
        self.generate.return_value = SimpleNamespace(text="")
        with self.assertRaisesRegex(
            AIProviderError, "empty response"
        ):
            ask_business_question("Analyze sales", self.orders)

    def test_timeout(self):
        self.generate.side_effect = TimeoutError()
        with self.assertRaisesRegex(
            AIProviderError, "TimeoutError"
        ):
            ask_business_question("Analyze sales", self.orders)

    def test_api_failure(self):
        self.generate.side_effect = RuntimeError()
        with self.assertRaisesRegex(
            AIProviderError, "RuntimeError"
        ):
            ask_business_question("Analyze sales", self.orders)


if __name__ == "__main__":
    unittest.main()

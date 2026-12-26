import os
import unittest
from unittest.mock import patch

from ai_provider import (
    AIProviderError,
    ask_business_question,
    get_provider,
)

from privacy_policy import get_demo_orders


class TestPrivacyBoundary(unittest.TestCase):

    def assert_early_rejection(self, provider, question, orders):
        with patch.dict(
            os.environ,
            {"AI_PROVIDER": provider},
            clear=True,
        ):
            with patch("ai_provider.build_ai_prompt") as prompt:
                with patch("ai_provider.get_provider") as factory:
                    with patch("ai_provider.OpenAIProvider") as openai:
                        with patch("ai_provider.GeminiProvider") as gemini:
                            with self.assertRaises(AIProviderError):
                                ask_business_question(question, orders)

                            prompt.assert_not_called()
                            factory.assert_not_called()
                            openai.assert_not_called()
                            gemini.assert_not_called()

    def test_openai_blocked_before_prompt_creation(self):
        self.assert_early_rejection(
            "openai", "Private question", []
        )

    def test_gemini_blocked_before_prompt_creation(self):
        self.assert_early_rejection(
            "gemini", "Private question", []
        )

    def test_matching_demo_data_cannot_bypass_generic_route(self):
        for provider in ("openai", "gemini"):
            with self.subTest(provider=provider):
                self.assert_early_rejection(
                    provider,
                    "Analyze sales",
                    get_demo_orders(),
                )

    def test_unknown_provider_rejected_before_processing(self):
        for provider in ("unknown", "", "unsupported"):
            with self.subTest(provider=provider):
                self.assert_early_rejection(
                    provider, "Private question", []
                )

    def test_configuration_errors_do_not_expose_values(self):
        secret = "CONFIDENTIAL-CONFIGURATION-123"

        with patch.dict(
            os.environ,
            {"AI_PROVIDER": secret},
            clear=True,
        ):
            with self.assertRaises(AIProviderError) as error:
                get_provider()

            self.assertNotIn(secret, str(error.exception))

            with self.assertRaises(AIProviderError) as error:
                ask_business_question("Analyze sales", [])

            self.assertNotIn(secret, str(error.exception))

    def test_local_mode_does_not_use_external_provider_factory(self):
        with patch.dict(
            os.environ,
            {"AI_PROVIDER": "mock"},
            clear=True,
        ):
            with patch("ai_provider.get_provider") as factory:
                response = ask_business_question(
                    "Analyze sales", get_demo_orders()
                )

                factory.assert_not_called()

        self.assertIn("62,000.00", response)
        self.assertIn("MOCK", response)


if __name__ == "__main__":
    unittest.main()

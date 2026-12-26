import json
import os

from ai_engine import build_ai_prompt
from privacy_policy import (
    DataSource,
    PrivacyPolicyError,
    prepare_external_demo_request,
    validate_external_prompt,
)


class AIProviderError(Exception):
    pass


class MockProvider:
    def generate(self, prompt):
        context = json.loads(prompt["input"])
        metrics = context["business_metrics"]
        sales = metrics["sales"]
        health = metrics["business_health"]

        if sales["total_orders"] == 0:
            return (
                "[MOCK RESPONSE]\n"
                "No business data is available for analysis."
            )

        return (
            "[MOCK RESPONSE - NOT AI GENERATED]\n"
            f"Total orders: {sales['total_orders']}\n"
            f"Total order value: {sales['total_order_value']:,.2f}\n"
            f"Pending deliveries: {sales['pending_orders']}\n"
            f"Pending delivery rate: "
            f"{health['pending_delivery_rate']}%\n"
            f"Delivery attention level: "
            f"{health['delivery_attention_level']}"
        )


class OpenAIProvider:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.model = os.getenv("OPENAI_MODEL", "").strip()

        if not self.api_key:
            raise AIProviderError("OPENAI_API_KEY is not configured.")

        if not self.model:
            raise AIProviderError("OPENAI_MODEL is not configured.")

    def generate(self, prompt):
        try:
            prompt = validate_external_prompt(prompt)
        except PrivacyPolicyError as error:
            raise AIProviderError(str(error)) from None

        try:
            from openai import OpenAI

            client = OpenAI(
                api_key=self.api_key,
                timeout=30.0,
                max_retries=0
            )

            response = client.responses.create(
                model=self.model,
                instructions=prompt["instructions"],
                input=prompt["input"],
                max_output_tokens=1000,
                store=False
            )

            answer = response.output_text

            if not answer or not answer.strip():
                raise AIProviderError("AI returned an empty response.")

            return answer.strip()

        except AIProviderError:
            raise

        except Exception as error:
            raise AIProviderError(
                f"AI request failed: {type(error).__name__}"
            ) from None



class GeminiProvider:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model = os.getenv("GEMINI_MODEL", "").strip()

        if not self.api_key:
            raise AIProviderError("GEMINI_API_KEY is not configured.")

        if not self.model:
            raise AIProviderError("GEMINI_MODEL is not configured.")

    def generate(self, prompt):
        try:
            prompt = validate_external_prompt(prompt)
        except PrivacyPolicyError as error:
            raise AIProviderError(str(error)) from None

        try:
            from google import genai
            from google.genai import types

            with genai.Client(
                api_key=self.api_key,
                vertexai=False,
                http_options=types.HttpOptions(timeout=30000)
            ) as client:
                response = client.models.generate_content(
                    model=self.model,
                    contents=prompt["input"],
                    config=types.GenerateContentConfig(
                        system_instruction=prompt["instructions"],
                        max_output_tokens=1000
                    )
                )

                answer = response.text

            if not answer or not answer.strip():
                raise AIProviderError("AI returned an empty response.")

            return answer.strip()

        except AIProviderError:
            raise
        except Exception as error:
            raise AIProviderError(
                f"Gemini request failed: {type(error).__name__}"
            ) from None


def get_provider():
    provider = os.getenv("AI_PROVIDER", "mock").strip().lower()

    if provider == "mock":
        return MockProvider()

    if provider == "openai":
        return OpenAIProvider()
    if provider == "gemini":
        return GeminiProvider()

    raise AIProviderError(
        "Unsupported AI provider configuration."
    )


def ask_business_question(question, orders):
    """Analyze business data locally without external AI access."""

    provider_name = os.getenv(
        "AI_PROVIDER", "mock"
    ).strip().lower()

    if provider_name in ("openai", "gemini"):
        raise AIProviderError(
            "External AI is restricted to the approved "
            "synthetic demonstration workflow."
        )

    if provider_name != "mock":
        raise AIProviderError(
            "Unsupported AI provider configuration."
        )

    prompt = build_ai_prompt(question, orders)

    return MockProvider().generate(prompt)


def ask_demo_question(question_id):
    """Generate an answer using approved synthetic data only."""

    try:
        question, orders = prepare_external_demo_request(
            DataSource.DEMO, question_id
        )
    except PrivacyPolicyError as error:
        raise AIProviderError(str(error)) from None

    prompt = build_ai_prompt(question, orders)

    return get_provider().generate(prompt)

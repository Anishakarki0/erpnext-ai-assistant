import json
import os

from ai_engine import build_ai_prompt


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
        f"AI provider '{provider}' is not configured."
    )


def ask_business_question(question, orders):
    prompt = build_ai_prompt(question, orders)
    provider = get_provider()

    return provider.generate(prompt)
